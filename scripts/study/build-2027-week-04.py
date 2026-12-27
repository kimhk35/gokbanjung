"""2027 week 4 (stored week 56): Matthew 3; Mark 1; Luke 3."""

from week_2027 import Week2027

w = Week2027(56, "2027-01-18/2027-01-24", [
    ("주의 길을 준비하라", "Prepare the way of the Lord",
     "주님을 더 가까이 모시기 위해 내 삶에서 곧게 펴고 싶은 길은 무엇인가요?",
     "예수님이 침례를 받으셨어요", "Jesus was baptized",
     "예수님은 왜 침례를 받으셨을까요?",
     "침례 이야기를 읽고, 요단강과 하늘과 비둘기를 그려 장면을 꾸며 보세요."),
    ("회개에 합당한 열매", "Fruits of repentance",
     "“우리가 무엇을 하리이까”라고 오늘 주님께 여쭌다면 어떤 대답을 들을 것 같나요?",
     "예수님을 따라 침례받아요", "Following Jesus into the water",
     "우리가 받는 침례는 예수님의 침례와 어떤 점이 비슷한가요?",
     "예수님의 침례와 오늘날의 침례를 보여 주는 그림에서 같은 점을 세 가지 찾아보세요."),
    ("모든 의를 이루기 위하여", "To fulfill all righteousness",
     "나의 침례를 떠올릴 때 다시 새기고 싶은 약속은 무엇인가요?",
     "침례받을 때 맺는 약속", "The promises we make",
     "침례받을 때 우리는 하나님께 어떤 약속을 하나요?",
     "침례의 약속을 지키는 내 모습을 그림으로 그려 보세요."),
    ("성령과 불로", "With the Holy Ghost and fire",
     "성신이 불처럼 내 마음을 따뜻하게 하거나 깨끗하게 했던 때는 언제인가요?",
     "위로하고 인도하는 성신", "The Holy Ghost comforts and guides",
     "성신은 어떤 점이 불과 같고, 어떤 점이 비둘기와 같을까요?",
     "확인받는 어린이 그림을 보며, 성신의 은사를 받는 것에 대해 이야기해 보세요."),
    ("하늘에서 들린 음성", "A voice from heaven",
     "하나님 아버지와 예수 그리스도와 성신이 따로 계시면서 하나로 일하신다는 사실은 나에게 어떤 힘이 되나요?",
     "성신의 음성을 들어요", "Listening to the Spirit",
     "성신의 속삭임을 잘 들으려면 어떻게 해야 할까요?",
     "담요, 나침반, 지도처럼 성신이 하시는 일을 떠올리게 하는 물건을 집에서 찾아보세요."),
    ("깨끗함을 받으라", "Be thou clean",
     "“원하시면 저를 깨끗하게 하실 수 있나이다”라는 간구를 나의 말로 바꾸면 무엇일까요?",
     "침례 요한이 회복한 신권", "John the Baptist restores the priesthood",
     "침례 요한은 조셉 스미스와 올리버 카우드리에게 무엇을 주었나요?",
     "교리와 성약 13편을 들으며 ‘침례’라는 말이 나오면 자리에서 일어나 보세요."),
])

# Monday: the forerunner prepares hearts.
w.follows(1, "adult", w.manual(1, None, "p_aU1UO", "도입 · 변화가 다가옵니다", "Introduction · Change was coming"),
          w.whole(1, "gs-mark", "Guide to the Scriptures · Mark"))
change = w.manual(1, "p_wpPLE", "p_nzsSf", "생각과 마음의 큰 변화", "A mighty change of mind and heart")
mark = w.part(1, "mark1", None, "p8", "마가복음 1:1~8 · 광야에서 외치는 소리", "Mark 1:1–8")
matt = w.part(1, "matt3", None, "p12", "마태복음 3:1~12 · 침례 요한의 외침", "Matthew 3:1–12")
w.follows(1, "adult", change, mark, matt)
w.helps(1, None, "title2", "이번 주 한눈에 보기", "This week at a glance")
w.related(w.helps(1, "title_number2", "p3", "천국, 독사의 자식, 키", "The kingdom of heaven, vipers, and the fan"), matt)

# Tuesday: repentance bears fruit.
fruits = w.manual(2, "p_x4JAA", "p_kV1GK", "회개에 합당한 열매", "Fruits worthy of repentance")
luke = w.part(2, "luke3", None, "p20", "누가복음 3:1~20 · 우리가 무엇을 하리이까", "Luke 3:1–20")
w.follows(2, "adult", fruits, luke, w.whole(2, "moro6", "Moroni 6:1–3"))
w.related(change, luke)
w.follows(2, "adult", w.manual(2, "p_k1kzO", "p_k1kzO", "회개에 관한 말씀", "A message about repentance"),
          w.whole(2, "nelson", "Russell M. Nelson · We Can Do Better and Be Better"))
w.manual(2, "p_dN0mK", "p_dN0mK", "예수 그리스도를 증거하는 상징", "Symbols that testify of Jesus Christ")
w.related(w.helps(2, "title_number9", "p13", "말씀이 요한에게 임한 이유", "Why the word came to John"), luke)

# Wednesday: the Savior’s baptism and mine.
bapt = w.manual(3, "p_twwm1", "p_zUWKb", "구주의 침례와 나의 침례", "The Savior’s baptism and mine")
jordan = w.part(3, "matt3", "title2", None, "마태복음 3:13~17 · 예수님의 침례", "Matthew 3:13–17")
jordan2 = w.part(3, "mark1", "title3", "p11", "마가복음 1:9~11 · 예수님의 침례", "Mark 1:9–11")
mosiah = w.whole(3, "mosiah18", "Mosiah 18:10, 13")
w.follows(3, "adult", bapt, jordan, jordan2, mosiah)
keys = w.manual(3, "p_fuZAs", "p_fuZAs", "요한이 지녔던 아론 신권", "The Aaronic Priesthood John held")
dc13, dc20 = w.whole(3, "dc13", "Doctrine and Covenants 13"), w.whole(3, "dc20", "Doctrine and Covenants 20:37, 46–60, 68–74")
w.follows(3, "adult", keys, dc13, dc20, w.whole(3, "dc107", "Doctrine and Covenants 107:20"))
w.related(fruits, dc20)

# Thursday: the doctrine of Christ and the baptism of fire.
nephi_task = w.manual(4, "p_rVJ4N", "p_qr3ZJ", "침례에 대해 더 배우기", "Learning more about baptism")
nephi = w.whole(4, "2ne31", "2 Nephi 31")
w.follows(4, "adult", nephi_task, nephi, w.clip(4, "figure9", "예수님의 침례", "The Baptism of Jesus"))
w.related(nephi_task, dc20)
fire = w.manual(4, "p_vza59", "p_elJ60", "불의 침례와 같은 성신", "Receiving the Holy Ghost is like a baptism of fire")
w.follows(4, "adult", fire, w.whole(4, "3ne9", "3 Nephi 9:20"),
          w.clip(4, "figure10", "성신의 침례 (영어)", "Baptism of the Holy Ghost"))
w.related(fire, matt, luke, nephi)
dove = w.manual(4, "p_gxUAB", "p_cxveG", "비둘기와 성신의 은사", "The dove and the gift of the Holy Ghost")
w.related(dove, jordan)
w.related(w.helps(4, "title_number5", "p4", "비둘기의 표적", "The sign of the dove"), jordan)

# Friday: three separate beings.
god = w.manual(5, "p_tmzKN", "p_llSSQ", "신회의 세 분", "The members of the Godhead")
voice = w.part(5, "luke3", "title2", None, "누가복음 3:21~38 · 하늘의 음성과 족보", "Luke 3:21–38")
w.follows(5, "adult", god, voice)
w.related(god, jordan, jordan2)
w.follows(5, "adult", w.manual(5, "p_rWLDw", "p_dtbCq", "신회에 관한 성구", "Scriptures about the Godhead"),
          w.whole(5, "gen1", "Genesis 1:26"), w.whole(5, "matt17", "Matthew 17:1–5"),
          w.whole(5, "john17", "John 17:1–3"), w.whole(5, "acts7", "Acts 7:55–56"))
w.related(w.helps(5, "title_number10", "p14", "누가가 전하는 계보", "Luke’s genealogy"), voice)

# Saturday: the rest of Mark 1.
heal = w.part(6, "mark1", "title4", None, "마가복음 1:12~45 · 권위 있는 가르침과 치유", "Mark 1:12–45")
w.manual(6, "p_emsXh", "p_juBzs", "경전 도움말의 질문", "Questions for the Scripture Helps")
w.related(w.helps(6, "title_number6", "p9", "서기관, 더러운 귀신, 나병", "Scribes, unclean spirits, and leprosy"), heal)
w.helps(6, "title12", None, "더 알아보기와 그림", "Learn more, videos, and images")

# Children and family course.
like = w.family(1, "p_zTNmY", "p_s3m2r", "예수님의 모범을 따라 침례받기", "Following Jesus by being baptized")
w.follows(1, "family", like, w.whole(1, "story-baptized", "New Testament Stories · Jesus Is Baptized", "family"),
          w.clip(1, "figure11", "예수님이 침례를 받으셨어요", "Jesus Is Baptized", "family"))
w.related(like, mark, jordan, jordan2, nephi)
w.follows(2, "family", w.family(2, "p_wfDMt", "p_qt0hC", "예수님의 침례 질문 네 가지", "Four questions about Jesus’s baptism"),
          w.whole(2, "rom6", "Romans 6:4", "family"),
          w.whole(2, "gs-baptism", "Guide to the Scriptures · Baptism, Baptize", "family"))
w.related(w.family(3, "p_mAEq8", "p_mAEq8", "침례 성약 살펴보기", "Our baptismal covenants"), mosiah, dc20)
ghost = w.family(4, "p_rd2hF", "p_iaMTw", "나를 위로하고 인도하는 성신", "The Holy Ghost comforts and guides me")
w.related(ghost, matt, jordan, nephi)
w.follows(5, "family", w.family(5, "p_oZVHG", "p_oZVHG", "성신이 돕는 방법 찾기", "How the Holy Ghost helps us"),
          w.whole(5, "john14", "John 14:26", "family"), w.whole(5, "john15", "John 15:26", "family"),
          w.whole(5, "2ne32", "2 Nephi 32:5", "family"),
          w.whole(5, "stevenson", "Gary E. Stevenson · Promptings of the Spirit", "family"))
w.related(w.family(6, "p_jciB2", "p_dRJ8z", "침례 요한과 아론 신권의 회복", "John the Baptist restored the Aaronic Priesthood"), dc13)
w.clip(6, "img_lnMaP", "침례를 받아 예수님의 모범을 따를 수 있어요", "I can follow Jesus by being baptized", "family", "activity")

w.write({"matt3": 17, "mark1": 45, "luke3": 38}, "2026-12-27")
