"""Run Nguyệt in a private local terminal. Mock is the default."""
import argparse
import asyncio
from collections import OrderedDict
from contextlib import ExitStack
import json
from pathlib import Path
import re
import sys

from prompt_toolkit.application import run_in_terminal
from prompt_toolkit.application.current import set_app
from prompt_toolkit.patch_stdout import patch_stdout
import yaml

from src.budget import Budget, BudgetExceeded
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
        '/status xem lượt hiện tại · /context xem mục đã chọn · /cost xem ngân sách\n'
        '/interrupt ngắt phản hồi · /exit thoát')


class NguyetRuntime(Runtime):
    """Process Nguyệt's terminal inputs in arrival order with per-viewer repeat suppression."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.presented_by_viewer = OrderedDict()
        self.context_viewer = None

    async def submit(self, event):
        if self.closed:
            raise RuntimeError('Runtime closed')
        if self.queue.full():
            return False
        # Unprocessed terminal input stays in the queue, out of other turns' history.
        self.queue.put_nowait(event)
        return True

    async def cycle(self, event):
        self.gateway.request_id = None
        self.gateway.last_usage = {}
        self.gateway.last_metrics = {}
        inserted, event = self.store.observe(event)
        if not inserted:
            return
        self.last_text = self.presented_by_viewer.pop(event.viewer, '')
        self.last_context = None
        self.context_viewer = event.viewer
        before = self.store.state()
        try:
            await super().cycle(event)
        finally:
            context = self.last_context or {}
            after = self.store.state()
            self.store.trace(event.viewer, {
                'event': event.id, 'outcome': 'nguyet_turn', 'request_id': self.gateway.request_id,
                'estimated_input_tokens': context.get('used'),
                'context_included': [
                    {'id': item['id'], 'layer': item['layer']} for item in context.get('included', [])
                ],
                'context_omitted': context.get('omitted', []),
                'state_before': before.model_dump(), 'state_after': after.model_dump(),
            })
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


async def run(directory, script=None, authorization=None, *, capacity_path=None, scope=None):
    profile, guidance, frame = configuration()
    lines = iter(script.read_text(encoding='utf-8').splitlines()) if script is not None else None
    with ExitStack() as resources:
        if authorization is None:
            budget = Budget(':memory:')
            resources.callback(budget.db.close)
            gateway = Gateway(MockCognitiveProvider(), budget)
        else:
            gateway = open_gateway(authorization, capacity_path=capacity_path, scope=scope)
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
                    active = runtime.active_event.viewer if runtime.active_event else '—'
                    print(f'Người xem hiện tại: {selected_viewer}. Đang trả lời: {active}. '
                          f'Hàng đợi: {runtime.queue.qsize()}.', flush=True)
                    if context:
                        print(f'Context [{runtime.context_viewer}] ước tính {context["used"]}/{profile.context_target} token. '
                              f'Số mục bị lược {len(context["omitted"])}.', flush=True)
                    continue
                elif text == '/context':
                    if runtime.last_context is None:
                        print('Chưa có context đã biên soạn.', flush=True)
                        continue
                    context = runtime.last_context
                    print(json.dumps({
                        'viewer': runtime.context_viewer,
                        'estimated_input_tokens': context['used'],
                        'included': [{'id': item['id'], 'layer': item['layer']} for item in context['included']],
                        'omitted': context['omitted'],
                    }, ensure_ascii=False, indent=2), flush=True)
                    continue
                elif text == '/cost':
                    if gateway.provider.is_mock:
                        report = gateway.budget.report()
                        liability = D(report['charged_or_ceiling_usd']) + D(report['reserved_usd'])
                        print(f'{report["requests"]} lượt API trong sổ. '
                              f'Tổng dự phòng {liability * VND_PER_USD:.3f} VND.', flush=True)
                    else:
                        costs = gateway.cost_report()
                        liability = costs['pending_usd'] + costs['settled_exposure_usd']
                        print(f'{costs["requests"]} lượt API trong sổ. '
                              f'Tổng dự phòng {liability * VND_PER_USD:.3f} VND. '
                              f'Còn {costs["remaining_attempts"]} lượt theo quyền chạy.', flush=True)
                        estimate = costs['reported_token_cost_usd']
                        reported = 'chưa có' if estimate is None else f'{estimate * VND_PER_USD:.3f} VND'
                        posted = costs['verified_posted_charge_usd']
                        verified = 'chưa xác minh' if posted is None else f'{posted * VND_PER_USD:.3f} VND'
                        print(f'Ước tính token đã báo cáo: {reported} ({costs["priced_requests"]} lượt có dữ liệu). '
                              f'Phí đã đối soát với nhà cung cấp: {verified}.', flush=True)
                        print(f'Dự phòng đang chờ: {costs["pending_usd"] * VND_PER_USD:.3f} VND. '
                              f'Nghĩa vụ đã ghi sổ: {costs["settled_exposure_usd"] * VND_PER_USD:.3f} VND '
                              f'(thiếu bằng chứng phân loại: {costs["unknown_settled_liability_usd"] * VND_PER_USD:.3f} VND). '
                              f'Dư địa theo hạn mức: {costs["available_headroom_usd"] * VND_PER_USD:.3f} VND.',
                              flush=True)
                        if costs['shadow_overruns']:
                            print(f'Cần kiểm tra {costs["shadow_overruns"]} lượt có dấu hiệu vượt dự phòng.', flush=True)
                    continue
                elif text == '/interrupt':
                    active = runtime.active_event
                    if active and runtime.inference and not runtime.inference.done():
                        await runtime.stop_active()
                        print(f'Đã ngắt lượt [{active.viewer}].', flush=True)
                    else:
                        print('Không có lượt đang trả lời.', flush=True)
                    continue
                else:
                    print('Lệnh chưa có. Gõ /help để xem lệnh.', flush=True)
                    continue
            try:
                event = Event(viewer=viewer, display_name=viewer, text=text, private=True)
            except ValueError:
                report_error('tin nhắn vượt giới hạn độ dài')
                if lines is not None:
                    return 1
                continue
            if not await runtime.submit(event):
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
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=DEFAULT_DIRECTORY)
    parser.add_argument('--ephemeral', action='store_true', help='Use an in-memory conversation store')
    parser.add_argument('--script', type=Path, help='Read one viewer message per line from a UTF-8 text file')
    parser.add_argument('--provider', choices=('mock', 'gemini'), default='mock')
    parser.add_argument('--authorization', type=Path, help='Private, current approval JSON for Gemini')
    parser.add_argument('--development-capacity', type=Path, help='Approved private development capacity JSON')
    parser.add_argument('--scope', choices=('B', 'C'), help='Owner-authorized live terminal scope')
    args = parser.parse_args()
    if (args.provider == 'gemini') != (args.authorization is not None):
        parser.error('--provider gemini requires --authorization; mock runs without authorization')
    if args.development_capacity is not None or args.scope is not None:
        if (args.provider != 'gemini' or args.development_capacity is None or args.scope is None
                or args.script is not None or args.ephemeral or not sys.stdin.isatty()):
            parser.error('A live terminal scope requires Gemini, both approvals and a persistent interactive session')
    try:
        directory = None if args.ephemeral else args.directory
        if args.script is None and sys.stdin.isatty() and sys.stdout.isatty():
            with patch_stdout():
                return asyncio.run(run(directory, authorization=args.authorization,
                                       capacity_path=args.development_capacity, scope=args.scope))
        return asyncio.run(run(directory, args.script, args.authorization,
                               capacity_path=args.development_capacity, scope=args.scope))
    except KeyboardInterrupt:
        return 0
    except (BudgetExceeded, ValueError, OSError) as exc:
        print(f'Không mở được phiên Nguyệt: {type(exc).__name__}. Kiểm tra cấu hình và quyền chạy.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
