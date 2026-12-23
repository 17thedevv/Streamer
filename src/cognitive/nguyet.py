"""Run Nguyệt in a private local terminal. Mock is the default."""
import argparse
import asyncio
from collections import Counter, OrderedDict
from contextlib import ExitStack
import json
from pathlib import Path
import re
import sqlite3
import sys
from typing import Literal

from prompt_toolkit.application import run_in_terminal
from prompt_toolkit.application.current import set_app
from prompt_toolkit.patch_stdout import patch_stdout
import yaml

from src.budget import Budget, BudgetExceeded
from src.cost_model import D
from src.culture import CultureEngine
from src.retrieval.embedding import DEFAULT_DIRECTORY as RAG_MODEL_DIRECTORY
from src.retrieval.embedding import EmbeddingError
from src.retrieval.service import LocalRetrieval
from .contracts import Event, Profile, Strict, redact
from .gateway import Gateway, MockCognitiveProvider
from .nguyet_mvp_live import VND_PER_USD, open_gateway
from .pragmatics import PragmaticGuidance, SituationFrame
from .runtime import Runtime
from .store import Conflict, Store
from .terminal import Terminal
from .voice import local_voice, speech_segments

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'configs/cognitive/nguyet.yaml'
GUIDANCE = ROOT / 'configs/pragmatics/enhanced.yaml'
DEFAULT_DIRECTORY = ROOT / 'artifacts/private/cognitive/nguyet'
VIEWER_ID = re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,39}')
HELP = ('/viewer ID đổi người xem · /say ID tin nhắn gửi hộ người xem\n'
        '/public on|off đổi phạm vi trong mock · /memory xem ký ức của người xem hiện tại\n'
        '/remember sở thích ghi nhớ khi đã có đồng ý · /correct ID sở thích sửa ký ức\n'
        '/forget ID xoá dữ liệu người xem · /state xem trạng thái lượt và phạm vi\n'
        '/status xem lượt hiện tại · /context xem mục đã chọn · /cost xem ngân sách\n'
        '/rag xem chế độ truy hồi · /rag rebuild dựng lại chỉ mục của người xem hiện tại\n'
        '/pause tạm dừng · /resume tiếp tục · /interrupt ngắt phản hồi · /exit thoát')


class LocalOptions(Strict):
    autonomy: bool = False
    culture: bool = False
    grounded_memory: bool = False
    retrieval: Literal['existing', 'semantic', 'hybrid', 'off'] = 'existing'
    voice: Literal['off', 'mock', 'windows-vi'] = 'off'


class AudienceQueue(asyncio.Queue):
    """Limit pending public chat from one viewer and combine pending exact repeats."""
    def __init__(self, maxsize):
        super().__init__(maxsize)
        self.per_viewer=max(1,(maxsize+1)//2)
        self.pending=Counter()
        self.public_messages=set()
        self.coalesced=0
        self.backpressure=0

    @staticmethod
    def public_key(event):
        if event.kind=='message' and event.origin=='viewer' and not event.private:
            return event.viewer,event.thread,event.text
        return None

    def try_add(self,event):
        key=self.public_key(event)
        if key is not None and key in self.public_messages:
            self.coalesced+=1
            return True
        if self.full() or key is not None and self.pending[event.viewer]>=self.per_viewer:
            self.backpressure+=1
            return False
        self.put_nowait(event)
        return True

    def put_nowait(self,event):
        super().put_nowait(event)
        key=self.public_key(event)
        if key is not None:
            self.public_messages.add(key)
            self.pending[event.viewer]+=1

    def get_nowait(self):
        event=super().get_nowait()
        key=self.public_key(event)
        if key is not None:
            self.public_messages.discard(key)
            self.pending[event.viewer]-=1
            if not self.pending[event.viewer]:
                del self.pending[event.viewer]
        return event


class NguyetRuntime(Runtime):
    """Process Nguyệt's terminal inputs in arrival order with per-viewer repeat suppression."""

    queue_type=AudienceQueue

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.presented_by_viewer = OrderedDict()
        self.context_viewer = None

    async def submit(self, event):
        if self.closed:
            raise RuntimeError('Runtime closed')
        if not self.queue.try_add(event):
            return False
        # Unprocessed terminal input stays in the queue, out of other turns' history.
        self.available.set()
        if (event.kind == 'message' and event.origin == 'viewer'
                and self.active_event and self.active_event.kind == 'idle' and self.inference):
            self.cancel_active()
        return True

    async def heartbeat(self):
        if not self.profile.autonomy:
            return False
        last=self.gateway.last_decision
        if last is None or last.action in ('listen','wait') or self.store.state().intention in ('listen','wait'):
            return False
        return await super().heartbeat()

    async def cycle(self, event):
        self.gateway.request_id = None
        self.gateway.last_usage = {}
        self.gateway.last_metrics = {}
        inserted, event = self.store.observe(event)
        if not inserted:
            return
        if event.kind == 'message' and event.origin == 'viewer':
            self.store.focus(event)
            self.participant = event
            self.viewer_epoch += 1
            self.last_activity = self.clock()
        audience = (event.viewer, event.thread, event.private)
        self.last_text = self.presented_by_viewer.pop(audience, '')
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
                self.presented_by_viewer[audience] = self.last_text
            if len(self.presented_by_viewer) > 80:
                self.presented_by_viewer.popitem(last=False)

    def invalidate_context(self):
        super().invalidate_context()
        self.presented_by_viewer.clear()
        self.context_viewer = None


def configuration(character=PROFILE):
    profile = Profile.model_validate(yaml.safe_load(character.read_text(encoding='utf-8')))
    guidance = PragmaticGuidance.model_validate(yaml.safe_load(GUIDANCE.read_text(encoding='utf-8')))
    name = profile.identity['name']
    frame = SituationFrame(
        kind='simulated_livestream',
        description=f'Giả lập do người vận hành đặt: {name} là host livestream, người xem ở xa gửi chat; '
                    'phân đoạn trò chuyện thường ngày. Không xác minh phát sóng ngoài đời.',
    )
    return profile, guidance, frame


async def run(directory, script=None, authorization=None, *, capacity_path=None, scope=None,
              autonomy=False, culture=False, voice_mode='off', character=PROFILE, grounded_memory=False,
              retrieval_mode='existing',rag_model_dir=RAG_MODEL_DIRECTORY):
    if authorization is not None and (autonomy or culture or voice_mode != 'off' or character != PROFILE
                                      or grounded_memory or retrieval_mode!='existing' or rag_model_dir!=RAG_MODEL_DIRECTORY):
        raise ValueError('Local experiments require mock mode')
    voices = local_voice(voice_mode)
    references = CultureEngine.load() if culture else None
    profile, guidance, frame = configuration(character)
    lines = iter(script.read_text(encoding='utf-8').splitlines()) if script is not None else None
    with ExitStack() as resources:
        if directory is not None:
            directory.mkdir(parents=True,exist_ok=True)
            lock=sqlite3.connect(directory/'.session-lock.sqlite',timeout=0,isolation_level=None)
            resources.callback(lock.close)
            try:
                lock.execute('BEGIN EXCLUSIVE')
            except sqlite3.OperationalError as exc:
                if exc.sqlite_errorcode in (sqlite3.SQLITE_BUSY,sqlite3.SQLITE_LOCKED):
                    raise Conflict('session_already_open') from exc
                raise
        if authorization is None:
            budget = Budget(':memory:')
            resources.callback(budget.db.close)
            gateway = Gateway(MockCognitiveProvider(), budget)
        else:
            gateway = open_gateway(authorization, capacity_path=capacity_path, scope=scope)
            resources.callback(gateway.budget.db.close)
        store = Store(':memory:' if directory is None else directory / 'cognitive.sqlite',profile,
                      grounded_memory=grounded_memory)
        resources.callback(store.db.close)
        retrieval=(LocalRetrieval(store,profile,rag_model_dir,retrieval_mode,culture=references)
                   if retrieval_mode!='existing' else None)
        return await chat(profile, guidance, frame, store, gateway, lines, autonomy=autonomy,
                          culture=references, voice=voices, retrieval=retrieval)


async def chat(profile, guidance, frame, store, gateway, lines, *, autonomy=False, culture=None, voice=None,
               retrieval=None):
    terminal = Terminal(lines is None and sys.stdin.isatty() and sys.stdout.isatty())
    name = store.character_name
    mode = 'mock' if gateway.provider.is_mock else 'gemini'
    selected_viewer = 'local'
    public = False
    failed = False

    async def present(text):
        viewer = runtime.active_event.viewer
        recipient = '' if viewer == 'local' else f' → {viewer}'
        line = f'{name}{recipient}: {text}\n'
        if voice is not None:
            await voice.play(text)
            if text.strip():
                print(line,end='',flush=True)
            return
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
        profile.model_copy(update={'autonomy': autonomy and gateway.provider.is_mock}), store, gateway, present,
        expression_chunk_size=3000, pragmatics=guidance, frame=frame, on_error=report_error, culture=culture,
        segment_speech=speech_segments if voice is not None else None,
        expression_timeout=30 if voice is not None else 10,
        retrieval=retrieval,
    )
    async def heartbeats():
        while True:
            await asyncio.sleep(1)
            await runtime.heartbeat()

    worker = asyncio.create_task(runtime.worker())
    heartbeat = asyncio.create_task(heartbeats()) if runtime.profile.autonomy else None
    print(f'{name} · livestream giả lập · {mode} · /help để xem lệnh', flush=True)
    if runtime.profile.autonomy or culture is not None or voice is not None:
        print(f'Thử nghiệm · chủ động: {runtime.profile.autonomy} · văn hoá: {culture is not None} '
              f'· phát âm thanh: {voice is not None}', flush=True)

    async def drain():
        pending=asyncio.create_task(runtime.queue.join())
        try:
            await asyncio.wait((pending,worker),return_when=asyncio.FIRST_COMPLETED)
            if worker.done():
                report_error('worker đã dừng')
        finally:
            pending.cancel()
            await asyncio.gather(pending,return_exceptions=True)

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
                elif command == '/public':
                    if not gateway.provider.is_mock or arguments not in (['on'], ['off']):
                        print('Cách dùng trong mock: /public on|off.', flush=True)
                        if lines is not None:
                            return 1
                        continue
                    public = arguments[0] == 'on'
                    print('Phạm vi chat mới: ' + ('công khai giả lập.' if public else 'riêng tư.'), flush=True)
                    continue
                elif text == '/memory':
                    print(json.dumps([m.model_dump() for m in store.memories(selected_viewer)],
                                     ensure_ascii=False, indent=2), flush=True)
                    continue
                elif command == '/remember':
                    fact = text[len(command):].strip()
                    try:
                        inserted = store.remember_preference(selected_viewer, fact)
                        print('Đã lưu sở thích riêng tư.' if inserted else 'Sở thích đã được lưu.', flush=True)
                    except ValueError:
                        print('Chỉ lưu sở thích đã được người xem hiện tại nói nguyên văn và đồng ý lưu.', flush=True)
                        if lines is not None:
                            return 1
                    continue
                elif command == '/forget':
                    if len(arguments) != 1 or not VIEWER_ID.fullmatch(arguments[0]):
                        print('Cách dùng: /forget ID.', flush=True)
                        if lines is not None:
                            return 1
                        continue
                    await runtime.forget(arguments[0])
                    print(f'Đã xoá dữ liệu hội thoại của [{arguments[0]}].', flush=True)
                    continue
                elif command == '/correct':
                    try:
                        if len(arguments)!=2:
                            raise ValueError('Missing correction')
                        await runtime.correct_preference(selected_viewer,*arguments)
                        print('Đã sửa ký ức và loại bỏ ngữ cảnh cũ.', flush=True)
                    except ValueError:
                        print('Dùng /memory lấy ID. Cần lời xác nhận mới của đúng người xem và sự đồng ý lưu.',
                              flush=True)
                        if lines is not None:
                            return 1
                    continue
                elif text == '/state':
                    print(json.dumps({'session':gateway.session_id,'last_context_viewer':runtime.context_viewer,
                                      'state':store.state().model_dump()},
                                     ensure_ascii=False,indent=2),flush=True)
                    continue
                elif text in ('/pause', '/resume'):
                    await runtime.pause(text == '/pause')
                    if lines is not None and text == '/resume':
                        await drain()
                    continue
                elif text == '/status':
                    context = runtime.last_context or {}
                    active = runtime.active_event.viewer if runtime.active_event else '—'
                    print(f'Người xem hiện tại: {selected_viewer}. Đang trả lời: {active}. '
                          f'Hàng đợi: {runtime.queue.qsize()}.', flush=True)
                    state = 'tạm dừng' if store.state().paused else 'sẵn sàng'
                    print(f'Trạng thái: {state}. Chat mới: ' + ('công khai giả lập.' if public else 'riêng tư.'),
                          flush=True)
                    print(f'Tin lặp đã gộp: {runtime.queue.coalesced}. '
                          f'Tin dừng vì giới hạn hàng đợi: {runtime.queue.backpressure}.',flush=True)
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
                        **({'retrieval':context['retrieval']} if 'retrieval' in context else {}),
                    }, ensure_ascii=False, indent=2), flush=True)
                    continue
                elif text in ('/rag','/rag rebuild'):
                    if retrieval is None:
                        print('Chế độ truy hồi: existing.',flush=True)
                        continue
                    if text=='/rag rebuild':
                        if retrieval.mode=='off':
                            print('Truy hồi đang tắt.',flush=True)
                            continue
                        try:
                            async with runtime.memory_change():
                                await retrieval.rebuild(Event(viewer=selected_viewer,text='',private=not public))
                        except (EmbeddingError, sqlite3.Error, OSError, ValueError, MemoryError) as exc:
                            print(f'Chưa dựng được chỉ mục: {exc if isinstance(exc, EmbeddingError) else type(exc).__name__}.',
                                  flush=True)
                            if lines is not None:
                                return 1
                    print(json.dumps(retrieval.diagnostics(),ensure_ascii=False),flush=True)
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
                event = Event(viewer=viewer, display_name=viewer, text=text, private=not public)
            except ValueError:
                report_error('tin nhắn vượt giới hạn độ dài')
                if lines is not None:
                    return 1
                continue
            if not await runtime.submit(event):
                print('Hàng đợi đã đầy hoặc người xem đã đạt giới hạn chờ.', flush=True)
                if lines is not None:
                    return 1
                continue
            if lines is not None:
                print(f'Chat [{viewer}]: {redact(text)}', flush=True)
                if not store.state().paused:
                    await drain()
                if failed:
                    return 1
        return int(failed)
    finally:
        if heartbeat is not None:
            heartbeat.cancel()
            await asyncio.gather(heartbeat, return_exceptions=True)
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
    parser.add_argument('--local-config', type=Path, help='YAML preset for local mock features')
    parser.add_argument('--character', type=Path, help='Alternative profile YAML for mock mode')
    parser.add_argument('--autonomy', action=argparse.BooleanOptionalAction, help='Enable bounded idle initiative in mock mode')
    parser.add_argument('--culture', action=argparse.BooleanOptionalAction, help='Enable reviewed culture in mock mode')
    parser.add_argument('--grounded-memory', action=argparse.BooleanOptionalAction,
                        help='Try contextual preference retrieval in mock mode')
    parser.add_argument('--retrieval',choices=('existing','semantic','hybrid','off'),help='Select a local retrieval mode')
    parser.add_argument('--rag-model-dir',type=Path,help='Directory with installed local E5 artifacts')
    parser.add_argument('--voice', choices=('off', 'mock', 'windows-vi'),
                        help='Windows local playback for mock or an installed Vietnamese system voice')
    args = parser.parse_args()
    if (args.provider == 'gemini') != (args.authorization is not None):
        parser.error('--provider gemini requires --authorization; mock runs without authorization')
    if (args.local_config or args.autonomy or args.culture or args.voice not in (None, 'off')) and args.provider != 'mock':
        parser.error('The local preset, autonomy, culture and voice require mock mode')
    if args.character is not None and args.provider!='mock':
        parser.error('--character requires mock mode')
    if args.grounded_memory and args.provider!='mock':
        parser.error('--grounded-memory requires mock mode')
    if (args.retrieval not in (None,'existing') or args.rag_model_dir is not None) and args.provider!='mock':
        parser.error('Experimental retrieval requires mock mode')
    if args.development_capacity is not None or args.scope is not None:
        if (args.provider != 'gemini' or args.development_capacity is None or args.scope is None
                or args.script is not None or args.ephemeral or not sys.stdin.isatty()):
            parser.error('A live terminal scope requires Gemini, both approvals and a persistent interactive session')
    try:
        preset = yaml.safe_load(args.local_config.read_text(encoding='utf-8')) if args.local_config else {}
        overrides = {name: value for name in ('autonomy', 'culture', 'voice', 'grounded_memory','retrieval')
                     if (value := getattr(args, name)) is not None}
        options = LocalOptions.model_validate({**LocalOptions.model_validate(preset).model_dump(), **overrides})
        directory = None if args.ephemeral else args.directory
        if args.script is None and sys.stdin.isatty() and sys.stdout.isatty():
            with patch_stdout():
                return asyncio.run(run(directory, authorization=args.authorization,
                                       capacity_path=args.development_capacity, scope=args.scope, autonomy=options.autonomy,
                                       culture=options.culture, voice_mode=options.voice, character=args.character or PROFILE,
                                       grounded_memory=options.grounded_memory,retrieval_mode=options.retrieval,
                                       rag_model_dir=args.rag_model_dir or RAG_MODEL_DIRECTORY))
        return asyncio.run(run(directory, args.script, args.authorization,
                               capacity_path=args.development_capacity, scope=args.scope, autonomy=options.autonomy,
                               culture=options.culture, voice_mode=options.voice, character=args.character or PROFILE,
                               grounded_memory=options.grounded_memory,retrieval_mode=options.retrieval,
                               rag_model_dir=args.rag_model_dir or RAG_MODEL_DIRECTORY))
    except KeyboardInterrupt:
        return 0
    except Conflict as exc:
        hints={'session_already_open':'Thư mục đang được một phiên Nguyệt khác sử dụng.',
               'Profile differs: use another character database':'Hồ sơ nhân vật khác. Chọn thư mục phiên khác.'}
        print(hints.get(exc.code,'Trạng thái phiên đã thay đổi.'),file=sys.stderr)
        return 1
    except (BudgetExceeded, ValueError, OSError, sqlite3.Error, yaml.YAMLError) as exc:
        print(f'Không mở được phiên Nguyệt: {type(exc).__name__}. Kiểm tra cấu hình và quyền chạy.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
