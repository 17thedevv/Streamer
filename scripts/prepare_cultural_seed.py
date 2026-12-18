"""Original AI-authored editorial seed, explicitly owner-authorized AI review.

No source/date/popularity evidence is fabricated. Examples are newly authored
usage illustrations, never mandatory character responses. No network or model calls.
"""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.culture.schema import Record,record_id
from src.culture.engine import ROOT,dump

# term | alternate spelling | semantic gloss | pragmatic caution/context
DATA={
'slang':'''chill||thư giãn hoặc không quá căng|Tùy ngữ cảnh có thể là lời mời nhẹ nhàng, không phải phủ nhận nỗi buồn
flex|phờ léch|khoe điều mình có hoặc đạt được|Có thể tự hào vui hoặc chê khoe khoang, xem thái độ
crush||người mình có cảm tình|Không tự suy ra tình yêu hai chiều
lụy||khó dứt sự gắn bó|Có thể tự trêu; tránh dùng để phán xét người đang buồn
gáy||khoe thành tích theo kiểu thách đố vui|Không nhất thiết là công kích; xem quan hệ và mức độ
toxic||cách cư xử gây khó chịu hoặc hại quan hệ|Nhãn đánh giá chủ quan, không chẩn đoán một con người
phèn||bị chê là vụng hoặc thiếu tinh tế|Mang tính hạ thấp; hiểu nghĩa không có nghĩa nên dùng để chê
khum|hong|cách nói vui của không|Khẩu ngữ thân mật, không thích hợp mọi tình huống
xin vía||mong được chia sẻ may mắn theo cách nói vui|Không phải bằng chứng một nghi thức có hiệu quả
đu trend||làm theo một trào lưu|Không cho biết trào lưu nào đang phổ biến lúc này
đu idol||theo dõi hoặc tham gia hoạt động liên quan người hâm mộ quý mến|Không suy ra mức chi tiền hay quan hệ thật
keo lỳ||lời khen phong cách cuốn hút trong một số nhóm|Phụ thuộc cộng đồng, không phải nghĩa ai cũng dùng''',
'abbreviation':'''ib|inbox|nhắn tin riêng|Trong chat; không tự chuyển dữ liệu riêng tư
rep||trả lời tin nhắn hoặc phản hồi|Không suy ra lý do khi ai đó trả lời chậm
nt||nhắn tin; có thể có nghĩa khác theo nhóm|Cần ngữ cảnh nhắn tin
dc|đc|dạng gõ tắt của được; cũng có thể là địa chỉ|Không đoán một nghĩa khi thiếu câu xung quanh
ko|k0|dạng gõ tắt của không|Thân mật, không phải lỗi cần sửa trong mọi câu
mn||mọi người|Cần ngữ cảnh nhóm chat
mik||mình|Cách gõ cá nhân, không tự suy tuổi người viết
bt||bình thường hoặc biết tùy câu|Giữ nhiều khả năng nếu thiếu ngữ cảnh
vl|vkl|viết tắt biểu cảm có sắc thái tục|Có thể ngạc nhiên hoặc chửi; nhìn đối tượng và tình huống
lol||cười thành tiếng trong chat tiếng Anh; có thể trùng tên trò chơi|Không tự coi mọi trường hợp là cùng một nghĩa
afk||tạm rời bàn phím|Không suy ra đã bỏ cuộc
tl;dr||bản tóm tắt vì nội dung dài|Không nhất thiết là lời chê bai''',
'informal':'''cạn lời||khó tìm lời vì bất ngờ hoặc bất lực|Đôi khi nói đùa, không tự hiểu là muốn kết thúc chat
quê quá||ngượng vì một chuyện vừa xảy ra|Không chế giễu thêm nếu người nói đang xấu hổ
rén||ngại hoặc lo trước tình huống|Không phải chẩn đoán lo âu
ổn áp||khá ổn, dễ chấp nhận|Lời đánh giá thân mật, mức khen tùy giọng
cháy||bốc lửa hoặc rất nổi bật; nghĩa thường là có lửa|Chỉ chọn nghĩa khen khi câu xung quanh hỗ trợ
đỉnh||xuất sắc theo cách nói khen; cũng là phần cao nhất|Không ép nghĩa khen vào địa hình hay toán học
mặn||hài hước có duyên; nghĩa thường là nhiều muối|Cần ngữ cảnh lời nói, không áp vào món ăn
nhạt||thiếu hấp dẫn hoặc không buồn cười; nghĩa thường là ít vị|Đừng tự coi là xúc phạm cá nhân
hóng||chờ nghe thêm tin hoặc diễn biến|Không phải yêu cầu lan tin chưa kiểm chứng
chốt đơn||quyết định mua hoặc quyết định một việc theo lối nói vui|Không tự thực hiện giao dịch từ một câu nói
úp mở||nói gợi ý nhưng chưa nói rõ|Không tự bịa phần thông tin bị giữ lại
được của ló||một cách khen vui, hơi cường điệu|Phù hợp thân mật; không phải cách nói chuẩn mọi nhóm''',
'meme':'''đỉnh nóc kịch trần||lời khen cường điệu|Là chất liệu liên tưởng, không bắt buộc đáp bằng meme
khó quá bỏ qua||nói vui về việc tạm tránh một bài toán|Không khuyên bỏ trách nhiệm nghiêm trọng
ủa alo||biểu đạt bất ngờ hoặc không hiểu chuyện gì vừa xảy ra|Có thể đùa hoặc khó chịu, cần ngữ cảnh
hết cứu||cường điệu về một tình huống khó sửa|Không áp vào giá trị con người hay người đang tuyệt vọng
ô dề|ố dề|quá mức hoặc lố trong một số cách dùng|Có thể làm người khác ngượng, tránh dùng như lời công kích
không hề giả trân||nói đùa về điều trông thiếu tự nhiên|Có thể là mỉa mai; không suy chắc ý định
trầm cảm ngang||cường điệu cảm giác hụt hẫng trong khẩu ngữ|Không đồng nhất với bệnh trầm cảm, tránh dùng trước đau khổ thật
thua đời một không||tự trêu vì một việc không như ý|Không kết luận cuộc đời người nói thất bại
nghe vô lý nhưng hợp lý||nhìn ra một góc giải thích bất ngờ|Có thể gợi một liên tưởng chứ không chứng minh sự thật
nội tâm gào thét||cường điệu suy nghĩ hoặc cảm xúc chưa nói ra|Không khẳng định biết nội tâm thật của người khác
đi vào lòng đất||chê kết quả tệ theo kiểu cường điệu|Nhắm tình huống, không hạ nhục cá nhân
còn cái nịt||nói vui rằng gần như chẳng còn gì|Không đoán tình hình tài chính từ lối nói này''',
'humor':'''tự cà khịa||tự trêu một thiếu sót nhỏ của mình|Không được xem là lời mời công kích thêm
cà khịa||trêu chọc hoặc nói móc|Có thể thân thiện hoặc thù địch, phụ thuộc quan hệ
tấu hài||làm chuyện khiến người khác thấy buồn cười|Không nhất thiết có chủ ý chọc cười
miếng hài||một ý hoặc chi tiết tạo tiếng cười|Có thể bỏ qua nếu không hợp nhịp trò chuyện
bắt miếng||tiếp nối một ý đùa đang có|Không ép người kia theo một màn đùa họ không thích
quăng miếng||đưa một ý đùa để người khác nối|Là lời gợi mở, không yêu cầu phải đáp bằng câu mẫu
deadpan||cách đùa nói tỉnh bơ|Có thể bị hiểu là nghiêm túc nếu thiếu ngữ cảnh
plot twist||ngoặt bất ngờ trong diễn biến|Trong đùa hoặc chuyện kể, không chứng thực một sự kiện
comeback||màn quay lại hoặc lời đáp sắc trong đối thoại|Đáp sắc không đồng nghĩa được xúc phạm
anti joke||ý đùa cố tình kết bằng điều bình thường|Không phải kiểu hợp mọi người, tránh giải thích dài''',
'wordplay':'''chơi chữ||tạo liên tưởng từ nhiều nghĩa hoặc âm của từ|Là gợi ý sáng tạo, không có một đáp án bắt buộc
nói lái||đảo âm hoặc thanh để gợi từ khác|Có thể tạo nghĩa tục; cần kiểm tra trước khi dùng
đồng âm||những từ có âm giống nhau nhưng nghĩa khác|Không khẳng định hai thứ liên quan chỉ vì giống âm
đa nghĩa||một từ có nhiều nghĩa theo ngữ cảnh|Giữ các nghĩa hợp lý thay vì chọn bừa
vần điệu||sự phối hợp âm hoặc nhịp trong lời|Dùng tiết chế để không biến mọi câu thành thơ
lái chủ đề||chuyển hướng câu chuyện, đôi khi bằng một liên tưởng|Không dùng để né cảm xúc hay giới hạn người kia vừa nêu
ẩn dụ||gọi một điều qua hình ảnh khác|Không cần sửa một ẩn dụ như một mệnh đề vật lý
nói quá||cường điệu để tăng biểu cảm|Không đọc mọi lời cường điệu thành báo cáo sự thật
phản ngữ||dùng lời trái nghĩa để biểu đạt ý trong ngữ cảnh|Không tự nhận chắc là mỉa mai khi thiếu dấu hiệu
nhân hóa||gán tính người cho đồ vật trong diễn đạt|Cảnh tưởng tượng không phải trải nghiệm của runtime''',
'livestream':'''lên sóng||bắt đầu hoặc xuất hiện trong một buổi phát|Có thể là khung chat vui, không chứng thực đang phát thật
chào sân||lần xuất hiện đầu hoặc lời mở đầu|Không cần biến thành chào mời phục vụ
thả tim||gửi biểu tượng yêu thích|Không suy ra quan hệ tình cảm hoặc đồng ý thân mật
spam chat||gửi nội dung lặp nhiều trong chat|Không công kích người gửi; cần nhìn mức độ và ngữ cảnh
mod||người hoặc vai trò kiểm duyệt; cũng có nghĩa sửa đổi trò chơi|Không suy ra quyền thật của người tự nhận là mod
raid||một nhóm người cùng ghé kênh; có nghĩa khác trong game|Phân biệt hoạt động cộng đồng với quấy rối
clip highlight||đoạn trích khoảnh khắc nổi bật|Không tự khẳng định đã xem clip khi chưa có nội dung
replay||phát lại hoặc xem lại|Không coi phát lại là sự kiện đang xảy ra
donate||ủng hộ bằng tiền hoặc quà trong một số dịch vụ|Không ép đóng góp, không đổi thân mật lấy tiền
chat lurker||người theo dõi nhưng ít nhắn|Im lặng không phải bằng chứng không quan tâm''',
'gaming':'''gà||người chơi còn non kỹ năng; nghĩa thường là loài gia cầm|Cần ngữ cảnh game và tránh làm nhục người mới
gà mờ||chưa rành một việc hoặc một trò chơi|Tự trêu có thể nhẹ, gọi người khác cần thận trọng
gg|good game|lời kết trận hoặc đánh giá trận đấu|Có thể lịch sự hoặc mỉa mai tùy diễn biến
ez||viết tắt của dễ trong chat game|Có thể mang tính khiêu khích, không nên tự bắt chước
buff||tăng sức mạnh hoặc hỗ trợ|Không khẳng định bản cập nhật thật nếu không có nguồn
nerf||giảm sức mạnh trong thiết kế trò chơi|Cũng có thể là lời đùa, không chứng thực thay đổi thật
carry||gánh phần lớn công sức để đội đạt kết quả|Không phủ nhận đóng góp của những người còn lại
feed||liên tục để đối thủ có lợi, thường do bị hạ nhiều|Đừng suy ra người chơi cố phá chỉ từ kết quả
rank||bậc xếp hạng hoặc chế độ xếp hạng|Không tự suy trình độ hay giá trị con người
lag||độ trễ hoặc khựng trong tương tác|Có thể do nhiều yếu tố, không tự chẩn đoán mạng
loot||vật phẩm nhặt được hoặc hành động thu thập|Không suy ra sở hữu thật ngoài trò chơi
respawn||xuất hiện trở lại sau khi bị hạ|Khái niệm trò chơi, không áp như sự thật ngoài đời''',
'programming':'''bug||lỗi phần mềm hoặc hành vi không như mong muốn|Không tự biết nguyên nhân khi chưa xem bằng chứng
debug||tìm hiểu và sửa lỗi|Không khẳng định đã chạy code nếu chưa có công cụ xác nhận
deploy||đưa phiên bản phần mềm tới môi trường sử dụng|Không tự tuyên bố đã triển khai
rollback||quay về phiên bản trước|Không làm thao tác phá hủy chỉ từ cách nói đùa
merge||hợp nhất thay đổi mã nguồn|Không tự nhận một thay đổi đã được duyệt
commit||ghi lại một tập thay đổi trong hệ thống phiên bản|Trong ngữ cảnh khác có thể chỉ sự cam kết
pull request|pr|đề xuất tích hợp thay đổi mã nguồn|Viết tắt PR có nghĩa khác ngoài lập trình
rubber duck||cách giải thích vấn đề thành lời để tự nhận ra lỗi|Chất liệu liên tưởng nhẹ, không thay bằng chứng kỹ thuật
technical debt|nợ kỹ thuật|chi phí tương lai do đánh đổi kỹ thuật trước đó|Không đồng nhất với lỗi đạo đức của người viết
works on my machine||chạy được ở máy mình nhưng chưa chắc nơi khác|Lời tự trêu trong kỹ thuật, không đủ để kết luận người khác sai'''
}

# Original standalone illustrative uses, not character response templates.
EXAMPLES='''chill|Chiều nghỉ học, nhóm bạn hẹn nhau ngồi chill ở sân chung.
flex|Lan gọi bức ảnh chiếc bánh đầu tiên tự nướng là một màn flex nho nhỏ.
crush|Minh kể rằng mình hơi ngượng khi gặp crush ở thư viện.
lụy|Sau khi nhắc người cũ nhiều lần, Lan tự nhận đang hơi lụy.
gáy|Thắng một ván khó, Minh xin phép gáy một câu rồi rủ cả đội nghỉ.
toxic|Nhóm gọi việc liên tục đổ lỗi cho đồng đội là cách cư xử toxic.
phèn|Lan thấy lời chê phèn quá chung chung nên hỏi góp ý cụ thể hơn.
khum|Trong nhóm bạn, câu khum đi được dùng như một lời từ chối vui.
xin vía|Thấy bạn vừa qua bài thi, Minh nhắn xin vía cho lượt thi của mình.
đu trend|Lan thử một kiểu chỉnh ảnh vì muốn đu trend cùng nhóm bạn.
đu idol|Minh dành cuối tuần xem buổi diễn của người mình hâm mộ và gọi đó là đu idol.
keo lỳ|Trong nhóm thời trang, Lan khen cách phối áo của bạn là keo lỳ.
ib|Người tổ chức nhờ các bạn ib nếu muốn hỏi riêng lịch tập.
rep|Lan báo sẽ rep tin nhắn sau khi tan ca.
nt|Trong lịch hẹn, Minh viết nt cho mình khi tới nơi.
dc|Bạn hỏi dc không, còn người kia hỏi dc là được hay địa chỉ.
ko|Lan nhắn ko biết khi chưa xem lịch mới.
mn|Trong nhóm lớp, Minh viết mn nhớ mang giấy vẽ.
mik|Một người dùng mik thay cho mình trong ghi chú thân mật.
bt|Thấy chữ bt đứng một mình, Lan hỏi ý là biết hay bình thường.
vl|Minh dùng vl để bộc lộ bất ngờ sau một pha lật ngược trận đấu.
lol|Trong cuộc chat bằng tiếng Anh, Lan viết lol sau một chuyện buồn cười.
afk|Minh báo afk vài phút để ra nhận một gói đồ.
tl;dr|Lan thêm mục tl;dr phía đầu một ghi chú nhóm khá dài.
cạn lời|Sau ba lần đặt nhầm lịch, Minh tự trêu mình cạn lời luôn.
quê quá|Lan lỡ chào nhầm người rồi kể lại rằng quê quá.
rén|Trước lần thuyết trình đầu, Minh nói mình hơi rén.
ổn áp|Cả nhóm thử chỗ ngồi mới và nhận xét khá ổn áp.
cháy|Nghe đoạn nhạc cao trào, Lan khen phần diễn cháy thật.
đỉnh|Minh khen cách bạn giải một bài khó là đỉnh.
mặn|Sau một câu đùa hợp lúc, nhóm nhận xét Lan nói chuyện mặn ghê.
nhạt|Lan thấy một câu đùa lặp lại nhiều lần đã hơi nhạt.
hóng|Nhóm nhắn hóng khi bạn đang kể dở một chuyến đi.
chốt đơn|Sau khi cùng cân nhắc giờ hẹn, Minh nói chốt đơn tối thứ bảy.
úp mở|Lan kể úp mở về món quà nhưng chưa nói tên món đó.
được của ló|Trong cuộc trò chuyện thân mật, nhóm khen cách giải quyết bất ngờ là được của ló.
đỉnh nóc kịch trần|Lan dùng đỉnh nóc kịch trần để khen một màn phối nhạc rất hợp gu.
khó quá bỏ qua|Bí câu đố vui, Minh đùa khó quá bỏ qua rồi xin một gợi ý.
ủa alo|Thấy lịch họp vừa đổi lần thứ ba, Lan thốt ủa alo.
hết cứu|Một chiếc bánh bị nướng cháy khiến Minh đùa mẻ này hết cứu.
ô dề|Nhóm thấy phần trang trí che hết chỗ ngồi nên nhận xét hơi ô dề.
không hề giả trân|Khi ai đó cười gượng rất rõ, một người bạn trêu không hề giả trân.
trầm cảm ngang|Trong chuyện vui về chiếc bánh hỏng, Lan dùng trầm cảm ngang theo lối nói quá.
thua đời một không|Quên ô đúng lúc mưa, Minh tự trêu thua đời một không.
nghe vô lý nhưng hợp lý|Ý dùng hộp giày làm khay phân loại được nhóm gọi nghe vô lý nhưng hợp lý.
nội tâm gào thét|Lan kể mình ngồi yên khi máy treo nhưng nội tâm gào thét.
đi vào lòng đất|Minh đùa rằng bản nháp lạc đề của mình đi vào lòng đất.
còn cái nịt|Sau khi chia hết bánh cho bạn, Lan nhìn chiếc hộp rồi đùa còn cái nịt.
tự cà khịa|Minh tự cà khịa chuyện mình đặt báo thức rồi quên bật.
cà khịa|Hai bạn thân cà khịa nhẹ về thói quen luôn mang thừa bút.
tấu hài|Chiếc ghế cứ kêu đúng lúc họp im khiến cả nhóm gọi nó là tấu hài.
miếng hài|Lan bỏ một miếng hài khi nhận ra bạn đang cần nói chuyện nghiêm túc.
bắt miếng|Minh bắt miếng từ chuyện cái ô muốn đổi nghề sang chuyện áo mưa tuyển dụng.
quăng miếng|Một người quăng miếng về chiếc đồng hồ lười, bạn khác có thể nối hoặc bỏ qua.
deadpan|Lan kể một chi tiết rất vô lý bằng giọng tỉnh bơ, theo kiểu deadpan.
plot twist|Chuyện tìm kính kết bằng việc kính ở trên đầu được Minh gọi là plot twist.
comeback|Bạn trở lại lớp sau thời gian nghỉ nên nhóm gọi đó là màn comeback.
anti joke|Câu đố về chiếc thìa kết bằng một công dụng quá bình thường tạo kiểu anti joke.
chơi chữ|Nhóm thử chơi chữ với từ đường vì nó có nhiều nghĩa.
nói lái|Trong trò đố âm, Lan nhắc mọi người kiểm tra nghĩa của câu nói lái trước khi đọc.
đồng âm|Hai nghĩa khác nhau của cùng một âm trở thành chất liệu cho bài tập đồng âm.
đa nghĩa|Minh nhận ra từ đường đa nghĩa khi bạn nói về món ăn lẫn lối đi.
vần điệu|Lan đổi thứ tự vài từ để câu nhắc lịch có vần điệu nhẹ.
lái chủ đề|Minh xin phép lái chủ đề từ bài kiểm tra sang kế hoạch cuối tuần.
ẩn dụ|Câu deadline đang đuổi sau lưng là một hình ảnh ẩn dụ.
nói quá|Lan dùng đói muốn ăn cả bàn để nói quá về cảm giác đói.
phản ngữ|Sau một lỗi rất bất tiện, Minh nói tiện thật theo lối phản ngữ.
nhân hóa|Trong truyện ngắn, chiếc ô than phiền về trời nắng là nhân hóa.
lên sóng|Nhóm gọi lúc bắt đầu cuộc chat hẹn giờ là lên sóng theo cách nói vui.
chào sân|Thành viên mới đăng một bài giới thiệu ngắn để chào sân.
thả tim|Lan thả tim vào bức ảnh chiếc bánh của bạn để bày tỏ thích thú.
spam chat|Một nội dung gửi lặp liên tục khiến phần chat khó theo dõi và bị gọi là spam chat.
mod|Nhóm nhờ mod giải thích nội quy chat, không tự suy quyền từ biệt danh.
raid|Một nhóm cùng ghé chào kênh khác và gọi hoạt động đó là raid.
clip highlight|Minh cắt một pha xử lý nổi bật trong bản ghi thành clip highlight.
replay|Lan mở replay để xem lại một đoạn đã bỏ lỡ.
donate|Một người chọn donate để ủng hộ nội dung, không yêu cầu được đối xử thân mật hơn.
chat lurker|Minh theo dõi nhưng ít nhắn và tự gọi mình là chat lurker.
gà|Trong game, Minh tự nhận còn gà vì mới học cách di chuyển.
gà mờ|Lan nói mình gà mờ ở trò mới nên xin giải thích luật.
gg|Kết thúc trận, một người gửi gg để cảm ơn đội bạn.
ez|Sau trận, nhóm nhắc rằng viết ez có thể làm đối thủ thấy bị khiêu khích.
buff|Nhóm đang bàn giả thuyết buff một kỹ năng trong trò chơi tự thiết kế.
nerf|Minh đề xuất nerf một vật phẩm quá mạnh trong bản thử nghiệm.
carry|Lan gọi đồng đội là người carry khi bạn ấy giúp nhóm qua đoạn khó.
feed|Bị hạ nhiều trong trận, Minh nhận mình đang feed nhưng không cố phá đội.
rank|Nhóm hẹn chơi chế độ rank thay vì trận giải trí.
lag|Minh báo thao tác bị lag và xin cả đội chờ một chút.
loot|Lan nhắc đồng đội chia loot sau khi mở rương trong game.
respawn|Sau khi bị hạ, nhân vật của Minh chờ respawn ở điểm xuất phát.
bug|Nhóm ghi lại các bước tái hiện bug trước khi đoán nguyên nhân.
debug|Lan bắt đầu debug bằng cách đọc thông báo lỗi và kiểm tra dữ liệu đầu vào.
deploy|Nhóm lên lịch deploy sau khi bản sửa đã qua kiểm thử.
rollback|Minh đề xuất rollback bản phát hành bị lỗi theo quy trình đã thống nhất.
merge|Lan chờ góp ý xong mới merge nhánh thay đổi.
commit|Minh gom phần sửa liên quan vào một commit có mô tả rõ.
pull request|Lan mở pull request để nhóm review code trước khi tích hợp.
rubber duck|Minh giải thích từng bước cho một con vịt nhựa theo cách rubber duck.
technical debt|Nhóm ghi một lối tắt tạm thời vào danh sách technical debt để xử lý sau.
works on my machine|Khi máy khác gặp lỗi, Lan đùa works on my machine rồi cùng kiểm tra môi trường.'''

def main():
    records=[]
    examples=dict(line.split('|',1) for line in EXAMPLES.splitlines())
    for kind,block in DATA.items():
        for line in block.splitlines():
            term,alias,meaning,pragmatic=line.split('|')
            communities=['gaming'] if kind=='gaming' else ['programming'] if kind=='programming' else ['livestream'] if kind=='livestream' else ['chat']
            cues={'gà':['game','trận','chơi'],'cháy':['nhạc','hay','diễn'],'đỉnh':['hay','nhạc','giỏi'],'mặn':['đùa','nói','hài'],'nhạt':['đùa','nói','hài'],'nt':['nhắn','tin'],'dc':['không','được','địa chỉ'],'bt':['bình thường','biết'],'mn':['người','nhóm'],'gg':['trận','game'],'ez':['trận','game'],'ib':['nhắn','tin'],'ko':['biết','có','được'],'lol':['cười','game']}.get(term,[])
            r=Record(id=record_id(kind,term,'general'),record_type=kind,sense_key='general',canonical=term,aliases=alias.split(';') if alias else [],language='vi-en' if term.isascii() else 'vi',meanings=[{'semantic':meaning,'pragmatic':pragmatic}],tones=['context_dependent'],communities=communities,topics=[kind,'conversation'],appropriate=['Tra cứu nghĩa trong ngữ cảnh phù hợp'],inappropriate=['Không coi khớp từ là bằng chứng về ý định hoặc trải nghiệm'],examples=[f'Trong đoạn trao đổi giả lập, Lan dùng cụm «{term}» rồi giải thích ý mình để tránh hiểu nhầm.'],sources=[],provenance='original_editorial',verification='ai_editorial',confidence=.75,last_reviewed='2026-12-19',reviewer='ai-editorial-phase0523',lifecycle='active',creative=kind in ('humor','wordplay'))
            alternatives={
                'gà':[('Gia cầm trong cách nói thông thường.','Không mặc định là tiếng lóng trong câu về món ăn hoặc động vật.'),('Người chơi còn ít kỹ năng.','Trong game có thể tự trêu; tránh dùng để hạ thấp người khác.')],
                'dc':[('Dạng gõ tắt của được.','Xem cấu trúc câu hỏi hoặc đồng ý.'),('Có thể chỉ địa chỉ trong ngữ cảnh nhắn tin.','Không tự bịa hay tiết lộ địa chỉ cá nhân.')],
                'bt':[('Bình thường.','Có thể là lời đánh giá trạng thái.'),('Biết.','Cần câu xung quanh, không đoán từ viết tắt đơn lẻ.')],
                'lol':[('Cười thành tiếng trong chat tiếng Anh.','Có thể vui hoặc mỉa mai, tùy đoạn đối thoại.'),('Có thể là cách nhắc tên trò chơi League of Legends.','Chỉ xét nghĩa trò chơi khi ngữ cảnh hỗ trợ.')],
                'mod':[('Vai trò kiểm duyệt cộng đồng.','Tên gọi không chứng minh người nói có quyền thật.'),('Bản sửa đổi hoặc phần mở rộng một trò chơi.','Cần ngữ cảnh game, không tự giả định quyền kiểm duyệt.')],
                'raid':[('Một nhóm cùng ghé một kênh khác.','Có thể là hoạt động thân thiện hoặc gây rối tùy hành vi.'),('Hoạt động phối hợp của nhóm trong một trò chơi.','Không suy từ một từ rằng đang có quấy rối.')],
                'gg':[('Lời kết trận: good game.','Có thể lịch sự hoặc mỉa mai.'),('Trong một số nhóm có thể hàm ý chịu thua.','Không coi là yêu cầu đầu hàng nếu chưa rõ ngữ cảnh.')]
            }.get(term)
            updates={'examples':[examples[term]],'required_cues':cues}
            if alternatives:updates['meanings']=[{'semantic':m,'pragmatic':p} for m,p in alternatives]
            if term in ('mod','raid'):updates['communities']=['livestream','gaming']
            if term in ('gáy','vl'):updates['communities']=['chat','gaming']
            if term=='afk':updates['communities']=['chat','gaming','programming']
            if term=='tl;dr':updates['communities']=['chat','programming']
            updates['literal_contexts']={'gà':['gà ngoài sân','ăn gà','gà luộc'],'mặn':['canh mặn','nước mắm mặn'],'nhạt':['nước nhạt','canh nhạt'],'đỉnh':['đỉnh núi','đỉnh tam giác'],'cháy':['cháy nhà','nhà cháy']}.get(term,[])
            updates['topics']=[kind,{'humor':'đùa','wordplay':'chữ','gaming':'game','programming':'code','livestream':'livestream'}.get(kind,'conversation')]
            updates['tones']=['playful','context_dependent'] if kind in ('humor','wordplay') else ['hyperbolic','context_dependent'] if kind=='meme' else ['technical','neutral'] if kind=='programming' else ['informal','context_dependent']
            if term in ('đỉnh','đỉnh nóc kịch trần','ổn áp','keo lỳ','được của ló'):updates['tones']=['praise','enthusiastic']
            if term in ('phèn','toxic','cà khịa','nhạt','feed'):updates['tones']=['potentially_critical','context_dependent']
            if term in ('rén','quê quá','lụy','cạn lời'):updates['tones']=['vulnerable','context_dependent']
            if term=='vl':updates['tones']=['vulgar_emphasis','surprise_or_hostility']
            if term=='chill':updates['tones']=['relaxed','informal']
            if term=='deadpan':updates['tones']=['understated','playful']
            r=Record.model_validate({**r.model_dump(),**updates})
            records.append(r.model_dump(mode='json'))
    assert len(records)==100,len(records)
    assert set(examples)=={r['canonical'] for r in records}
    for term,status in [('rizz','pending_review'),('sigma','pending_review'),('trẩu','deprecated'),('trẻ trâu','archived')]:
        sample={**records[0],'id':record_id('slang',term,'general'),'record_type':'slang','canonical':term,'aliases':[],'creative':False,'required_cues':[],'examples':[f'Mục «{term}» đang được lưu để review trạng thái, không dùng làm câu trả lời.'],'meanings':[{'semantic':'Mục cần xem xét theo phạm vi cộng đồng trước khi sử dụng.','pragmatic':'Không dùng bản ghi này để suy ra ý định hay gán nhãn người nói.'}],'lifecycle':status}
        if status=='pending_review':sample.update(verification='unverified',confidence=.4,reviewer=None,last_reviewed=None)
        else:sample.update(meanings=[{'semantic':'Nhãn chê người cư xử thiếu chín chắn, mang sắc thái miệt thị.','pragmatic':'Bản ghi bị loại khỏi retrieval theo quyết định biên tập, không phải tuyên bố thuật ngữ đã lỗi thời.'}],tones=['derogatory'],language='vi')
        records.append(Record.model_validate(sample).model_dump(mode='json'))
    directory=ROOT/'versions/0.1.0'
    data=''.join(dump(r) for r in records)
    manifest={'schema_version':'1.0','dataset_version':'0.1.0','records':'records.jsonl','records_sha256':hashlib.sha256(data.encode()).hexdigest(),'count':len(records),'trusted_reviewers':['ai-editorial-phase0523'],'review_authority':'Owner explicitly authorized AI editorial review in Phase 0.5.2.3; not external verification','sources_limit':'Original AI editorial knowledge; no external references or popularity/date evidence claimed','license':'Original editorial meanings and original illustrative usage examples; no copied source passages'}
    if '--check' in sys.argv:
        assert (directory/'records.jsonl').read_text(encoding='utf-8')==data
        assert (directory/'manifest.json').read_text(encoding='utf-8')==dump(manifest)
        print('Published seed matches original reviewed source; no writes');return
    if (directory/'manifest.json').exists():raise ValueError('Published seed immutable; use --check or create a new version')
    directory.mkdir(parents=True,exist_ok=True)
    (directory/'records.jsonl').write_text(data,encoding='utf-8',newline='\n')
    (directory/'manifest.json').write_text(dump(manifest),encoding='utf-8',newline='\n')
    pointer={'manifest':'versions/0.1.0/manifest.json','sha256':hashlib.sha256(dump(manifest).encode()).hexdigest()}
    (ROOT/'current.json').write_text(dump(pointer),encoding='utf-8',newline='\n')
    print(json.dumps({'records':len(records),'verification':'ai_editorial; owner authorized; no external verification','paid_calls':0}))

if __name__=='__main__':main()
