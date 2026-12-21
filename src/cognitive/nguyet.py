"""Run Nguyệt in a private local terminal. Mock is the default."""
import argparse
import asyncio
from collections import OrderedDict
from contextlib import ExitStack
from pathlib import Path
import re
import sys

from prompt_toolkit.application import run_in_terminal
from prompt_toolkit.application.current import set_app
from prompt_toolkit.patch_stdout import patch_stdout
import yaml

from src.budget import Budget
from src.cost_model import D
from .contracts import Event, Profile, redact
from .gateway import Gateway, MockCognitiveProvider
from .nguyet_mvp_live import VND_PER_USD, open_gateway
from .pragmatics import PragmaticGuidance, SituationFrame
from .runtime import Runtime
from .store import Store
from .terminal import Terminal

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'configs/cognitive/nguyet.yaml'
GUIDANCE = ROOT / 'configs/pragmatics/enhanced.yaml'
DEFAULT_DIRECTORY = ROOT / 'artifacts/private/cognitive/nguyet'
VIEWER_ID = re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,39}')
HELP = ('/viewer ID đổi người xem · /say ID tin nhắn gửi hộ người xem\n'
        '/status xem context · /cost xem ngân sách · /interrupt ngắt phản hồi · /exit thoát')


class NguyetRuntime(Runtime):
    """Use the last response in this viewer's conversation for repeat suppression."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.presented_by_viewer = OrderedDict()

    async def cycle(self, event):
        self.last_text = self.presented_by_viewer.pop(event.viewer, '')
        try:
            await super().cycle(event)
        finally:
            if self.last_text:
                self.presented_by_viewer[event.viewer] = self.last_text
            if len(self.presented_by_viewer) > 80:
                self.presented_by_viewer.popitem(last=False)


def configuration():
    profile = Profile.model_validate(yaml.safe_load(PROFILE.read_text(encoding='utf-8')))
    guidance = PragmaticGuidance.model_validate(yaml.safe_load(GUIDANCE.read_text(encoding='utf-8')))
    name = profile.identity['name']
    frame = SituationFrame(
        kind='simulated_livestream',
        description=f'Giả lập do người vận hành đặt: {name} là host livestream, người xem ở xa gửi chat; '
                    'phân đoạn trò chuyện thường ngày. Không xác minh phát sóng ngoài đời.',
    )
    return profile, guidance, frame


async def run(directory, script=None, authorization=None):
    profile, guidance, frame = configuration()
    lines = iter(script.read_text(encoding='utf-8').splitlines()) if script is not None else None
    with ExitStack() as resources:
        if authorization is None:
            budget = Budget(':memory:')
            resources.callback(budget.db.close)
            gateway = Gateway(MockCognitiveProvider(), budget)
        else:
            gateway = open_gateway(authorization)
            resources.callback(gateway.budget.db.close)
        if directory is not None:
            directory.mkdir(parents=True, exist_ok=True)
        store = Store(':memory:' if directory is None else directory / 'cognitive.sqlite', profile)
        resources.callback(store.db.close)
        return await chat(profile, guidance, frame, store, gateway, lines)


async def chat(profile, guidance, frame, store, gateway, lines):
    terminal = Terminal(lines is None and sys.stdin.isatty() and sys.stdout.isatty())
    name = store.character_name
    mode = 'mock' if gateway.provider.is_mock else 'gemini'
    selected_viewer = 'local'
    failed = False

    async def present(text):
        viewer = runtime.active_event.viewer
        recipient = '' if viewer == 'local' else f' → {viewer}'
        line = f'{name}{recipient}: {text}\n'
        if terminal.session is None:
            print(line, end='', flush=True)
            return
        app = terminal.session.app

        def write():
            app.output.write(line)
            app.output.flush()

        with set_app(app):
            await run_in_terminal(write)

    def report_error(kind):
        nonlocal failed
        failed = True
        print(f'Lượt trả lời dừng do {kind}.', flush=True)

    runtime = NguyetRuntime(
        profile, store, gateway, present,
        expression_chunk_size=3000, pragmatics=guidance, frame=frame, on_error=report_error,
    )
    worker = asyncio.create_task(runtime.worker())
    print(f'{name} · livestream giả lập · {mode} · /help để xem lệnh', flush=True)
    try:
        while True:
            try:
                line = next(lines) if lines is not None else await terminal.read()
            except (EOFError, StopIteration):
                break
            text = line.strip()
            if text == '/exit':
                break
            if not text:
                continue
            viewer = selected_viewer
            if text.startswith('/'):
                command, *arguments = text.split(maxsplit=2)
                if command in ('/viewer', '/say'):
                    expected = 1 if command == '/viewer' else 2
                    if len(arguments) != expected or not VIEWER_ID.fullmatch(arguments[0]):
                        usage = '/viewer ID' if command == '/viewer' else '/say ID tin nhắn'
                        print(f'Cách dùng: {usage}. ID bắt đầu bằng chữ cái Latin.', flush=True)
                        if lines is not None:
                            return 1
                        continue
                    if command == '/viewer':
                        selected_viewer = arguments[0]
                        print(f'Người xem hiện tại: {selected_viewer}', flush=True)
                        continue
                    viewer, text = arguments
                elif text == '/help':
                    print(HELP, flush=True)
                    continue
                elif text == '/status':
                    context = runtime.last_context or {}
                    print(f'Context ước tính {context.get("used", 0)}/{profile.context_target} token. '
                          f'Số mục bị lược {len(context.get("omitted", []))}. '
                          f'Người xem hiện tại: {selected_viewer}.', flush=True)
                    continue
                elif text == '/cost':
                    report = gateway.budget.report()
                    liability = D(report['charged_or_ceiling_usd']) + D(report['reserved_usd'])
                    suffix = '' if gateway.provider.is_mock else f' Còn {gateway.attempts_left} lượt theo quyền chạy.'
                    print(f'{report["requests"]} lượt API trong sổ. Tổng dự phòng {liability * VND_PER_USD:.3f} VND.'
                          f'{suffix}', flush=True)
                    continue
                elif text == '/interrupt':
                    await runtime.stop_active()
                    continue
                else:
                    print('Lệnh chưa có. Gõ /help để xem lệnh.', flush=True)
                    continue
            if not await runtime.submit(Event(viewer=viewer, display_name=viewer, text=text, private=True)):
                print('Hàng đợi đã đầy.', flush=True)
                continue
            if lines is not None:
                print(f'Chat [{viewer}]: {redact(text)}', flush=True)
                await runtime.queue.join()
                if failed:
                    return 1
        return int(failed)
    finally:
        await runtime.close()
        worker.cancel()
        await asyncio.gather(worker, return_exceptions=True)


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=DEFAULT_DIRECTORY)
    parser.add_argument('--ephemeral', action='store_true', help='Use an in-memory conversation store')
    parser.add_argument('--script', type=Path, help='Read one viewer message per line from a UTF-8 text file')
    parser.add_argument('--provider', choices=('mock', 'gemini'), default='mock')
    parser.add_argument('--authorization', type=Path, help='Private, current approval JSON for Gemini')
    args = parser.parse_args()
    if (args.provider == 'gemini') != (args.authorization is not None):
        parser.error('--provider gemini requires --authorization; mock runs without authorization')
    try:
        directory = None if args.ephemeral else args.directory
        if args.script is None and sys.stdin.isatty() and sys.stdout.isatty():
            with patch_stdout():
                return asyncio.run(run(directory, authorization=args.authorization))
        return asyncio.run(run(directory, args.script, args.authorization))
    except KeyboardInterrupt:
        return 0
    except (ValueError, OSError) as exc:
        print(f'Không mở được phiên Nguyệt: {type(exc).__name__}. Kiểm tra cấu hình và quyền chạy.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
