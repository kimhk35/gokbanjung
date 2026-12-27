"""2027 week 2 (stored week 54): Matthew 2; Luke 2."""

from week_2027 import Week2027

w = Week2027(54, "2027-01-04/2027-01-10", [
    ("구유에 누인 구주", "The Savior in a manger",
     "구주의 탄생 이야기에서 너무 익숙해서 그냥 지나쳤던 장면은 무엇인가요?",
     "선지자들이 기다린 아기", "The baby the prophets awaited",
     "옛날 선지자들은 예수님에 대해 무엇을 미리 알려 주었나요?",
     "손꼽아 기다리는 날을 하나씩 말하고, 선지자들이 기다린 일을 경전에서 찾아보세요."),
    ("성전에서 만난 두 증인", "Two witnesses in the temple",
     "시므온과 안나처럼 오래 기다리면서도 하나님 가까이에 머무르게 하는 것은 무엇인가요?",
     "예수님이 태어나셨어요", "Jesus was born",
     "이야기 속 인물 가운데 누가 되어 보고 싶나요?",
     "가족이 목자, 천사, 마리아, 요셉 역할을 나누어 탄생 이야기를 연기해 보세요."),
    ("별을 따라온 사람들", "Those who followed the star",
     "동방박사들이 먼 길을 간 것처럼, 나는 주님을 찾기 위해 어떤 수고를 기꺼이 하고 있나요?",
     "그림으로 만나는 탄생 이야기", "Picturing the story",
     "예수님이 태어나신 것이 왜 감사한가요?",
     "탄생 이야기의 한 장면을 그리거나 작은 돌멩이로 꾸며 보세요."),
    ("밤에 떠난 가족", "A family leaves by night",
     "나와 가족을 지켜 준 하나님의 인도를 느낀 적이 있나요?",
     "예수님처럼 자라요", "Growing like Jesus",
     "지혜와 키가 자라고, 하나님과 사람에게 사랑스러워진다는 것은 무슨 뜻일까요?",
     "키를 재고, 책 한 쪽을 읽고, 좋아하는 성구를 나누고, 한 사람을 도와주세요."),
    ("내 아버지 집에", "In my Father’s house",
     "열두 살 예수님의 대답에서 나는 무엇을 배우나요?",
     "하나님 아버지의 일을 해요", "Doing Heavenly Father’s work",
     "우리는 하나님 아버지의 일을 어떻게 도울 수 있나요?",
     "하나님 아버지의 일을 돕는 방법을 종이에 적거나 그려서 붙여 보세요."),
    ("네 방향으로 자라기", "Growing in four ways",
     "지혜, 몸, 하나님과의 관계, 사람과의 관계 가운데 올해 더 자라고 싶은 것은 무엇인가요?",
     "이번 주 이야기 다시 보기", "Looking back at the story",
     "이번 주에 가장 기억에 남는 장면은 무엇인가요?",
     "활동 페이지를 하면서 탄생 이야기를 순서대로 말해 보세요."),
])

# Monday: the birth, then what its details may teach about the Savior.
intro = w.manual(1, None, "p_l6GQB", "도입 · 그분을 알아본 사람들", "Introduction · Those who recognized Him")
signs = w.manual(1, "p_yAbMu", "p_hmxmD", "탄생 이야기에 담긴 상징", "Symbols in the story of the Savior’s birth")
birth = w.part(1, "luke2", None, "p21", "누가복음 2:1~21 · 구주의 탄생과 목자들", "Luke 2:1–21")
w.follows(1, "adult", signs, birth, w.whole(1, "john6", "John 6:31–35, 48–51"),
          w.whole(1, "john10", "John 10:11–15"), w.whole(1, "john8", "John 8:12"))
w.follows(1, "adult", w.manual(1, "p_pjRos", "p_pjRos", "탄생 이야기 영상", "The Nativity on video"),
          w.clip(1, "figure9", "아기 예수: 예수님 탄생 이야기", "The Christ Child"))
w.helps(1, None, "title2", "이번 주 한눈에 보기", "This week at a glance")
w.related(w.helps(1, "title_number5", "p13", "베들레헴, 구유, 강보", "Bethlehem, the manger, and swaddling clothes"), birth)

# Tuesday: Simeon and Anna, with the table of witnesses.
witness = w.manual(2, "p_y6grt", "p_cQNj3", "그리스도의 탄생을 목격한 사람들", "Witnesses of the birth of Christ")
temple = w.part(2, "luke2", "title3", "p39", "누가복음 2:22~39 · 시므온과 안나", "Luke 2:22–39")
w.follows(2, "adult", witness, temple)
w.related(witness, birth)
w.related(w.helps(2, "title_number7", "p14", "마리아가 드린 제물", "Mary’s offering in the temple"), temple)
w.follows(2, "adult", w.manual(2, "p_oLDqU", "p_oLDqU", "증인들의 영상", "Videos of the witnesses"),
          w.clip(2, "figure10", "그리스도의 탄생을 알게 된 목자들", "Shepherds Learn of the Birth of Christ"),
          w.clip(2, "figure12", "성전에 간 아기 그리스도", "The Christ Child Presented at the Temple"))

# Wednesday: the Wise Men and their gifts.
magi = w.part(3, "matt2", None, "p12", "마태복음 2:1~12 · 동방박사들의 경배", "Matthew 2:1–12")
w.related(witness, magi)
w.related(w.helps(3, "title_number2", "p6", "동방박사와 세 가지 예물", "The Wise Men and their gifts"), magi)
w.clip(3, "figure11", "동방 박사들이 아기 예수를 찾다", "The Wise Men Seek Jesus")

# Thursday: revelation that protects a family.
protect = w.manual(4, "p_nTFOc", "p_zCJds", "가족을 지키는 계시", "Revelation to protect a family")
flight = w.part(4, "matt2", "title2", None, "마태복음 2:13~23 · 애굽으로 피한 가족", "Matthew 2:13–23")
w.follows(4, "adult", protect, flight)
w.related(w.helps(4, "title_number4", "p8", "헤롯 왕은 누구였나", "Who was King Herod?"), flight, magi)
w.follows(4, "adult", w.manual(4, "p_u5jJm", "p_u5jJm", "부모를 위한 자료", "Resources for parents"),
          w.whole(4, "uchtdorf", "Dieter F. Uchtdorf · Jesus Christ Is the Strength of Parents"),
          w.clip(4, "figure13", "첫 번째 성탄절의 정신", "The Spirit of the First Christmas"))

# Friday: the twelve-year-old Jesus.
boy = w.manual(5, "p_hdwcf", "p_mrZat", "아버지의 일에 전념하신 어린 예수님", "The boy Jesus and His Father’s business")
twelve = w.part(5, "luke2", "p40", "p51", "누가복음 2:40~51 · 성전의 열두 살 예수님", "Luke 2:40–51")
w.follows(5, "adult", boy, twelve)
w.follows(5, "adult", w.manual(5, "p_eHrLn", "p_vHaiX", "조셉 스미스 역이 더해 주는 것", "What the Joseph Smith Translation adds"),
          w.whole(5, "jst-matt3", "Joseph Smith Translation, Matthew 3:24–26"))
w.related(w.helps(5, "title_number8", "p15", "예수님의 어린 시절", "The childhood of Jesus"), twelve)

# Saturday: one verse about growth.
growth = w.manual(6, "p_t3q1t", "p_kO4AC", "개인적인 성장의 본보기", "An example of personal growth")
w.follows(6, "adult", growth, w.part(6, "luke2", "p52", None, "누가복음 2:52 · 자라 가신 예수님", "Luke 2:52"))
w.follows(6, "adult", w.manual(6, "p_wpobF", "p_lQ4Gj", "함께 부를 찬송", "A hymn to sing"),
          w.whole(6, "walk-with-jesus", "Hymn · I Will Walk with Jesus"))
w.manual(6, "p_tV6s7", "p_qDpHH", "경전 도움말의 질문", "Questions for the Scripture Helps")
w.helps(6, "title10", None, "더 알아보기와 그림", "Learn more, videos, and images")

# Children and family course.
old = w.family(1, "p_rGZY5", "p_k5xqq", "예수님을 기다린 선지자들", "Prophets testified that Jesus would be born")
w.follows(1, "family", old, w.whole(1, "hel14", "Helaman 14:2–5", "family"), w.whole(1, "isa7", "Isaiah 7:14", "family"),
          w.whole(1, "isa9", "Isaiah 9:6", "family"), w.whole(1, "1ne11", "1 Nephi 11:18", "family"),
          w.whole(1, "nelson", "Russell M. Nelson · The Lord Jesus Christ Will Come Again", "family"))
w.related(old, birth, magi)
born = w.family(2, "p_rFA0v", "p_zAdOs", "예수님이 태어나셨어요", "Jesus Christ was born")
w.follows(2, "family", born, w.whole(2, "story-savior", "New Testament Stories · The Savior Is Born", "family"),
          w.clip(2, "figure14", "구주께서 태어나셨어요", "The Savior Is Born", "family"))
w.related(born, birth, temple, magi)
w.follows(3, "family", w.family(3, "p_uFASI", "p_fiB6l", "그림과 돌멩이로 나타내기", "Drawings and rock pictures"),
          w.clip(3, "figure15", "돌멩이로 그림 만드는 법 (영어)", "Learn to Make Pictures from Rocks", "family"))
grow = w.family(4, "p_zA9EI", "p_m3GJw", "예수님처럼 자라기", "Growing as Jesus did")
w.follows(4, "family", grow, w.clip(4, "figure16", "모든 일에 균형 잡기 (영어)", "Balance in All Things", "family"))
w.related(grow, twelve)
work = w.family(5, "p_i6wdA", "p_eE7Ax", "하나님 아버지의 일을 하신 예수님", "Jesus did Heavenly Father’s work")
w.follows(5, "family", work, w.whole(5, "story-boy", "New Testament Stories · The Boy Jesus", "family"),
          w.clip(5, "figure17", "예수님의 어린 시절", "The Boy Jesus", "family"))
w.related(work, twelve)
w.family(6, "p_yk3L3", "p_k6YPD", "여러 가지 방법으로 가르치기", "Use a variety of teaching methods")
w.clip(6, "img_cWQJ1", "예수님이 태어나셨어요", "Jesus Christ was born", "family", "activity")

w.write({"matt2": 23, "luke2": 52}, "2026-12-27")
