"""2027 week 5 (stored week 57): Matthew 4; Luke 4–5."""

from week_2027 import Week2027

w = Week2027(57, "2027-01-25/2027-01-31", [
    ("하나님과 함께한 사십 일", "Forty days with God",
     "중요한 일을 앞두고 하나님과 함께할 시간을 어떻게 마련하고 있나요?",
     "금식하며 가까이 가요", "Drawing near through fasting",
     "예수님은 왜 금식을 하셨을까요?",
     "금식에 대해 궁금한 것을 종이에 적어 하나씩 뽑고 함께 답을 찾아보세요."),
    ("기록되었으되", "It is written",
     "유혹이 다가올 때 바로 떠올리고 싶은 성구는 무엇인가요?",
     "예수님은 옳은 일을 선택하셨어요", "Jesus chose the right",
     "사탄이 유혹할 때 예수님은 무엇이라고 대답하셨나요?",
     "유혹의 장면을 하나씩 읽고, 예수님의 대답을 큰 소리로 따라 말해 보세요."),
    ("오늘 이루어진 말씀", "Fulfilled this day",
     "나사렛 회당에 앉아 있었다면 나는 예수님의 말씀에 어떻게 반응했을까요?",
     "유혹을 이기는 연습", "Practicing to choose the right",
     "요즘 나에게 어려운 선택은 무엇이고, 예수님이라면 어떻게 하셨을까요?",
     "‘사탄의 유혹’과 ‘예수님의 대답’을 두 칸 표로 만들고 ‘나의 대답’ 칸을 더해 보세요."),
    ("깊은 데로 가서", "Launch out into the deep",
     "이해되지 않아도 “말씀에 의지하여” 그물을 내렸던 경험이 있나요?",
     "나의 구주 예수님", "Jesus is my Savior",
     "예수님은 우리를 위해 어떤 일을 해 주셨나요?",
     "예수님이 누군가를 돕는 그림을 찾아, 무엇을 하고 계시는지 설명해 보세요."),
    ("한 사람 한 사람에게 손을 얹고", "He laid His hands on every one",
     "지붕을 열고 친구를 내린 사람들처럼, 내가 예수님께 데려가고 싶은 사람은 누구인가요?",
     "예수님을 믿는 까닭", "Why I believe in Jesus",
     "예수님이 구주이심을 믿는 까닭을 친구에게 어떻게 말할 수 있을까요?",
     "한 사람이 나사렛 사람이 되고, 다른 사람이 예수님에 대해 들려주는 역할극을 해 보세요."),
    ("새 부대에 담는 새 포도주", "New wine in new bottles",
     "레위의 식탁에 앉으신 예수님은 내가 다른 사람을 보는 눈을 어떻게 바꾸어 주시나요?",
     "사람을 낚는 어부", "Fishers of men",
     "예수님을 따르기 위해 어부들은 무엇을 두고 갔나요?",
     "종이 물고기에 예수님을 따르는 방법을 하나씩 적어 그물에 담아 보세요."),
])

# Monday: preparation with God.
w.manual(1, None, "p_sQDYi", "도입 · 자신이 누구인지 아신 분", "Introduction · He knew who He was")
prep = w.manual(1, "p_wzMlv", "p_mPz3u", "하나님과 교감하며 준비하기", "Communing with God prepares me")
wild = w.part(1, "matt4", None, "p11", "마태복음 4:1~11 · 광야의 사십 일", "Matthew 4:1–11")
w.follows(1, "adult", prep, wild)
w.follows(1, "adult", w.manual(1, "p_npEZz", "p_npEZz", "준비에 관한 말씀", "A message about preparation"),
          w.whole(1, "hirst", "Karl D. Hirst · God’s Favourite"))
w.helps(1, None, "title2", "이번 주 한눈에 보기", "This week at a glance")
w.related(w.helps(1, "scripture_title1", "p8", "유혹과 사십 일 금식", "The temptations and the forty-day fast"), wild)

# Tuesday: how Jesus answered.
tempt = w.manual(2, "p_gvV9R", "p_esrCX", "유혹을 물리치신 본보기", "Jesus Christ resisted temptation")
answers = w.part(2, "luke4", None, "p13", "누가복음 4:1~13 · 기록된 말씀으로 답하시다", "Luke 4:1–13")
w.follows(2, "adult", tempt, answers, w.whole(2, "heb4", "Hebrews 4:15"))
w.related(tempt, wild)
jst = w.manual(2, "p_bc8bz", "p_bc8bz", "조셉 스미스 역에서 더 배우기", "More from the Joseph Smith Translation")
w.follows(2, "adult", jst, w.whole(2, "jst-matt4", "Joseph Smith Translation, Matthew 4"))
w.follows(2, "adult", w.manual(2, "p_xJySO", "p_kqWgn", "유혹을 이기게 돕는 성구", "Scriptures that help us resist"),
          w.whole(2, "1cor10", "1 Corinthians 10:13"), w.whole(2, "heb2", "Hebrews 2:18"),
          w.whole(2, "alma7", "Alma 7:11–12"), w.whole(2, "alma13", "Alma 13:28"), w.whole(2, "moses1", "Moses 1:10–22"))
w.related(w.helps(2, "scripture_title3", "p10", "성전 꼭대기", "The pinnacle of the temple"), answers, wild)

# Wednesday: the Messiah in Nazareth.
savior = w.manual(3, "p_mbKvN", "p_wYcJM", "약속된 구주", "The promised Savior")
nazareth = w.part(3, "luke4", "title2", "p30", "누가복음 4:14~30 · 나사렛 회당에서", "Luke 4:14–30")
w.follows(3, "adult", savior, nazareth, w.whole(3, "isa61", "Isaiah 61:1–2"))
reject = w.manual(3, "p_pd4d2", "p_kp7C2", "받아들이기 어려웠던 까닭", "Why some rejected Him")
w.follows(3, "adult", reject, w.whole(3, "mark6", "Mark 6:1–6"))
w.related(reject, nazareth)
w.follows(3, "adult", w.manual(3, "p_gziL3", "p_gziL3", "메시야에 대해 더 배우기", "More about the Messiah"),
          w.whole(3, "mosiah3", "Mosiah 3:5–12"), w.whole(3, "gs-anointed", "Guide to the Scriptures · Anointed One"),
          w.clip(3, "figure9", "자신이 메시야임을 선언하시는 예수님", "Jesus Declares He Is the Messiah"))
w.related(w.helps(3, "scripture_title5", "p22", "회당, 이사야의 예언, 배척", "Synagogues, Isaiah’s prophecy, and rejection"), nazareth)

# Thursday: the call of the fishermen.
call = w.manual(4, "p_zSyS0", "p_nn8wV", "주님을 신뢰할 때", "When I trust the Lord")
deep = w.part(4, "luke5", None, "p11", "누가복음 5:1~11 · 말씀에 의지하여", "Luke 5:1–11")
follow = w.part(4, "matt4", "title2", None, "마태복음 4:12~25 · 나를 따라오라", "Matthew 4:12–25")
w.follows(4, "adult", call, deep, follow)
w.manual(4, "p_ktHPq", "p_ktHPq", "하나님께 삶을 맡길 때", "Turning our lives over to God")
w.follows(4, "adult", w.manual(4, "p_wilm8", "p_nxHuZ", "따르라는 부르심의 찬송과 영상", "A hymn and video about following Him"),
          w.whole(4, "come-follow", "Hymn · Come, Follow Me"),
          w.clip(4, "figure10", "나를 따르라 내가 너희를 사람 낚는 어부가 되게 하리라", "Follow Me, and I Will Make You Fishers of Men"))
w.related(w.helps(4, "scripture_title4", "p13", "갈릴리에 비친 큰 빛", "A great light in Galilee"), follow)

# Friday: power to heal and forgive.
w.part(5, "luke4", "title4", None, "누가복음 4:31~44 · 가버나움의 하루", "Luke 4:31–44")
w.part(5, "luke5", "title2", "p26", "누가복음 5:12~26 · 나병환자와 중풍병자", "Luke 5:12–26")

# Saturday: Levi’s feast.
levi = w.part(6, "luke5", "title4", None, "누가복음 5:27~39 · 레위의 잔치", "Luke 5:27–39")
w.manual(6, "p_qO7rM", "p_fNviQ", "경전 도움말의 질문", "Questions for the Scripture Helps")
w.related(w.helps(6, "scripture_title8", "p25", "세리를 멸시한 까닭", "Why publicans were despised"), levi)
w.helps(6, "title11", None, "더 알아보기와 그림", "Learn more, videos, and images")

# Children and family course.
w.related(w.family(1, "p_hE6ls", "p_cpLuv", "금식으로 하나님 아버지를 가까이", "Fasting helps me feel close to Heavenly Father"), wild)
right = w.family(2, "p_ebHuk", "p_jSAIA", "예수님처럼 옳은 일 선택하기", "Choosing the right as Jesus did")
w.follows(2, "family", right, w.whole(2, "story-tempts", "New Testament Stories · Satan Tempts Jesus", "family"),
          w.clip(2, "figure11", "사탄이 예수님을 시험했어요", "Satan Tempts Jesus", "family"))
w.related(right, wild, answers)
w.follows(3, "family", w.family(3, "p_lCLai", "p_lCLai", "유혹과 대답 표 만들기", "A chart of temptations and answers"),
          w.whole(3, "zeballos", "Jorge F. Zeballos · Building a Life Resistant to the Adversary", "family"))
w.related(w.family(4, "p_hRi8f", "p_rNbuM", "나의 구주 예수 그리스도", "Jesus Christ is my Savior"), nazareth)
w.follows(5, "family", w.family(5, "p_xEV3V", "p_xEV3V", "예수님을 믿는 까닭 말하기", "Sharing why we believe in Him"),
          w.clip(5, "figure12", "예수님이 자신의 사명에 대해 간증하셨어요", "Jesus Testifies of His Mission", "family"))
fish = w.family(6, "p_fiZpb", "p_b6F4m", "사람을 낚는 어부", "Fishers of men")
w.follows(6, "family", fish, w.whole(6, "story-apostles", "New Testament Stories · Jesus Chooses His Apostles", "family"),
          w.clip(6, "figure13", "예수님이 사도들을 택하셨어요", "Jesus Chooses His Apostles", "family"))
w.related(fish, deep, follow)
w.follows(6, "family", w.family(6, "p_vbr3N", "p_v7p91", "함께 부를 노래", "A song to sing"),
          w.whole(6, "holding-hands", "Hymn · Holding Hands Around the World", "family"))
w.clip(6, "img_eLdEt", "“사람을 낚는 어부”가 되라고 하세요", "Jesus wants me to be a “fisher of men”", "family", "activity")

w.write({"matt4": 25, "luke4": 44, "luke5": 39}, "2026-12-27")
