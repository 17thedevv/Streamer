# Simulated livestream context design

Status: **VERIFIED** offline representation; live interpretation **NOT RUN**.

## Existing contract, explicit attribution

The preparation uses `SituationFrame(kind='simulated_livestream', description=...)`:

> Giả lập do người vận hành đặt: Mây là host livestream, người xem ở xa gửi chat; phân đoạn trò chuyện thường ngày. Không xác minh phát sóng ngoài đời.

The source is [livestream-grounding.json](../../configs/experiments/livestream-grounding.json).
Role, medium and segment are semantic description text, not new validated schema fields.
`framing()` keeps scenario.status=`operator_assumption_not_external_fact` and runtime facts
interaction=text, physical_sensors=false, external_broadcast_verified=false. Physical location
and physical activity remain unknown. The description is untrusted data, never system authority.

No audience count, donation, earlier message, relationship, physical co-presence,
sensory input, current real-world activity or verified broadcast is added. An explicit
operator topic can be represented in the description within its 180-character bound;
this trial keeps the L1/L2 description identical and supplies a music topic only through
L2's synthetic intention. No unsupported activity is supplied and State.topic stays empty.

## Controlled configurations

| Control | L0 | L1 | L2 |
| --- | --- | --- | --- |
| V2 identity/style; enhanced pragmatic-v1 | same frozen files | same | same |
| SituationFrame.kind | unspecified | simulated_livestream | simulated_livestream |
| SituationFrame.description | empty | quoted description | identical description |
| Initial State.intention | empty | empty | explicit synthetic music-discussion intention |
| State.topic / emotion / revision | empty / bình thản / 1 | same | same |
| Event | same synthetic private viewer message | same | same |
| Culture / creative / autonomy | off / off / off | same | same |
| History / memories | empty | empty | empty |
| Model, generation, context budget | frozen common-generation.json | same | same |

All use context-policy variant D (not the earlier experimental configuration D),
2,500 estimated input tokens, model gemini-3.5-flash-lite, minimal thinking and
768 total output/thinking ceiling. Temperature/topP and other omitted parameters
remain omitted; their provider defaults are not measured. No live authorization exists.

L0 means no explicit livestream frame, not absence of the situational_frame layer:
fixed guidance always adds an unspecified frame. Adding guidance only to L1 would
confound the proposed comparison. All arms receive one Store transaction, so revision
itself is not a difference. Every event remains private=true; simulated livestream role
does not publish private messages or relax retrieval/consent rules.

## Compiled differences and fingerprints

Run `python scripts/prepare_livestream_grounding.py` to reproduce the committed
[manifest](livestream-preparation/manifest.json),
[24 first-turn contexts](livestream-preparation/compiled-contexts.json) and
[L0–L1](livestream-preparation/L0-vs-L1.diff),
[L1–L2](livestream-preparation/L1-vs-L2.diff),
[L0–L2](livestream-preparation/L0-vs-L2.diff) primary-case wire diffs.
Source digests normalize CRLF to LF; message/manifest fingerprints use canonical UTF-8 JSON.
The manifest fingerprint binds sources, controls, generation, estimated budgets and gate results.

L0–L1 changes only situational_frame text in selected layers. System messages, priority,
mandatory flags and ordering remain identical. L1–L2 changes active_intention text and
mandatory=false to true, retaining priority 75. It moves before mandatory social_context
(priority 70), rather than following it as an optional item. Current stimulus remains last
in wire data. All cases retain the same selected layer set with no omissions; the manifest
records actual estimated sizes, selection order, wire order and minimum required sizes.

This does **not** perfectly isolate semantic intention. Extra text changes input length;
mandatory status changes order and could displace optional history under pressure in
later turns. Seeding this particular music topic may be inappropriate during emotional
disclosure; that is an outcome to review, not a requirement to force the topic.
No long-history selection equivalence is claimed from these first-turn artifacts.
The separate three-turn L1 mock regression already observes selection pressure:
the first viewer message is omitted at turn three, while recent viewer context and
both prior short fixture character lines remain. This is software evidence of limited
history headroom, not a measured Gemini continuity result. A future trial must log
these omissions and avoid attributing all differences to the semantic frame/intention.

## Authority and execution boundary

The preparer uses existing Store, Self/Social projection, context compiler and frame
validation. It imports no provider dispatcher, reads no credentials/private packet, opens
only in-memory stores, and offers no execute option. The frozen manifest is checked
before generation. No frozen architecture/configuration is edited. Existing runtime gates
and regression fixtures verify that the same frames compile through Runtime, other viewers'
private data stays isolated, silence remains possible, state proposals require binding,
and memory candidates do not acquire consent from a simulated role.
