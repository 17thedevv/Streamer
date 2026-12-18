"""Freeze independently authored retrieval queries/labels, never search to label."""
import json
import hashlib
from pathlib import Path
import sys
import unicodedata
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.culture import CultureEngine

# query | expected canonical terms (; separated) | explicit community (optional)
CASES='''mình xin vía thi tốt|xin vía|
minh xin via thi tot|xin vía|
Mai nhóm mình chill chút nhé|chill|
Bạn ấy gọi đó là màn FLEX|flex|
Tớ chưa dám nói với crush|crush|
Mình khum biết nữa|khum|
Bạn hong đi à|khum|
Trận này xong cho mình gáy chút|gáy|gaming
Mình thấy cách đổ lỗi ấy toxic|toxic|
Cái đó phèn là sao nhỉ|phèn|
Ib cho mình giờ hẹn nha|ib|chat
Bạn ấy rep chậm|rep|
Bạn nt cho mình nhé|nt|chat
dc không nhỉ|dc|chat
Mình ko biết|ko|chat
mn trong nhóm đọc giúp nhé|mn|chat
mik xin nghỉ hôm nay|mik|
bt là biết hay bình thường|bt|chat
Trận này bất ngờ vl|vl|gaming
lol câu đó vui ghê|lol|chat
afk một chút nha|afk|gaming
Thêm tl;dr ở đầu giúp|tl;dr|programming
Mình cạn lời luôn|cạn lời|
Quê quá vì nhận nhầm bạn|quê quá|
Mình rén trước buổi nói chuyện|rén|
Nhìn khá ổn áp|ổn áp|
Nhạc hay phần diễn cháy quá|cháy|
Cậu giải giỏi, đỉnh ghê|đỉnh|
Cách nói chuyện mặn thật|mặn|
Miếng đùa đó hơi nhạt|nhạt|
Mình hóng phần tiếp theo|hóng|
Chốt đơn giờ hẹn vậy nha|chốt đơn|
Bạn ấy úp mở chuyện món quà|úp mở|
Làm được vậy, được của ló|được của ló|
Đỉnh nóc kịch trần luôn|đỉnh nóc kịch trần|
Khó quá bỏ qua rồi xin gợi ý|khó quá bỏ qua|
Ủa alo chuyện gì vậy|ủa alo|
Cái bánh này hết cứu|hết cứu|
Trang trí hơi ố dề|ô dề|
Không hề giả trân nha|không hề giả trân|
Còn cái nịt trong hộp|còn cái nịt|
Mình đang tự cà khịa thôi|tự cà khịa|
Cậu bắt miếng được không|bắt miếng|
Một plot twist nhỏ cuối truyện|plot twist|
Đó là một kiểu deadpan|deadpan|
Mình thích chơi chữ|chơi chữ|
Nói lái có thể khó hiểu|nói lái|
Hai từ đồng âm khác nghĩa|đồng âm|
Ẩn dụ không phải chuyện thật|ẩn dụ|
Ví dụ nhân hóa cái ghế|nhân hóa|
Nay lên sóng sớm ghê|lên sóng|
Cho mình chào sân chút|chào sân|
Thả tim cho chiếc bánh|thả tim|
Đó là spam chat|spam chat|livestream
mod có thể là gì|mod|
Nhóm chuẩn bị raid|raid|gaming
Xem clip highlight sau nhé|clip highlight|
Mở replay giúp mình|replay|
Không cần donate đâu|donate|
Mình là chat lurker|chat lurker|
Mình còn gà trong game|gà|
Gà mờ trong game này|gà mờ|
gg trận vừa rồi|gg|
ez ở cuối trận|ez|
Đề nghị buff vật phẩm|buff|gaming
Vật phẩm này bị nerf|nerf|gaming
Bạn carry cả đội|carry|gaming
Mình feed nhưng không cố ý|feed|gaming
Hôm nay chơi rank|rank|gaming
Mạng lag quá|lag|
Chia loot đều nha|loot|gaming
Chờ respawn rồi đi tiếp|respawn|gaming
Lỗi này là bug khó tìm|bug|programming
Nhóm đang debug code|debug|programming
Mai deploy phiên bản mới|deploy|programming
Phải rollback về bản trước|rollback|programming
Chờ review rồi merge|merge|programming
Một commit nhỏ thôi|commit|programming
Mở pull request để review code|pull request|programming
PR này cần review code|pull request|programming
Thử rubber duck xem|rubber duck|programming
Đây là nợ kỹ thuật|technical debt|programming
works on my machine chưa đủ|works on my machine|programming
Bạn giải thích cụm đó nhé|xin vía|
Mình ăn gà luộc||
Món canh mặn||
Nước này hơi nhạt||
Lên đỉnh núi||
Nhà có đồ bị cháy||
Đây là một từ chưa có trong bộ dữ liệu: zzzabc||
gg||
dc||
bt||
nt||
ko||
reporter đang viết tin||
buffalo đi trên cánh đồng||
commitment là một từ dài||
replaying là từ tiếng Anh||
rizz||
sigma||
trẩu||
trẻ trâu||
gà ngoài sân nhưng tối mình chơi game||
canh mặn nhưng câu đùa nhạt|nhạt|
Bạn chào mình bình thường thôi||'''

def main():
    records=CultureEngine.load().records
    ids={r.canonical:r.id for r in records}
    out=Path('benchmarks/phase0523');out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for index,line in enumerate(CASES.splitlines(),1):
        text,terms,community=line.split('|')
        r={'id':f'culture-dev-{index:03}','text':text,'communities':[community] if community else [],'expected_ids':[ids[t] for t in terms.split(' ; ') if t],'context':'Mình muốn xin vía may mắn.' if text=='Bạn giải thích cụm đó nhé' else '', 'label_status':'AI editorial development expectation; not independent human gold','split':'culture_dev_only'}
        rows.append(r)
    rows.append({**rows[0],'id':'culture-dev-nfd','text':unicodedata.normalize('NFD',rows[0]['text'])})
    data=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows)
    if (out/'manifest.json').exists():
        assert (out/'retrieval_dev.jsonl').read_bytes()==data.encode(), 'Frozen labels changed; create a separate evaluation version'
        print(json.dumps({'frozen_cases':len(rows),'unchanged':True,'writes':0}));return
    (out/'retrieval_dev.jsonl').write_text(data,encoding='utf-8',newline='\n')
    (out/'manifest.json').write_text(json.dumps({'cases':len(rows),'sha256':hashlib.sha256(data.encode()).hexdigest(),'purpose':'Frozen before first engine evaluation; explicit labels, not search-derived','quality_limit':'Local AI editorial labels; external/human validation pending'},indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'frozen_cases':len(rows),'paid_calls':0}))

if __name__=='__main__':main()
