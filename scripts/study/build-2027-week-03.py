"""2027 week 3 (stored week 55): John 1."""

from week_2027 import Week2027

w = Week2027(55, "2027-01-11/2027-01-17", [
    ("태초에 계신 분", "In the beginning",
     "예수님이 태초부터 하나님 아버지와 함께 계셨다는 사실은 나에게 왜 소중한가요?",
     "태어나시기 전의 예수님", "Jesus before He was born",
     "예수님은 태어나시기 전에 어디에서 누구와 함께 사셨나요?",
     "아기 때 사진을 보며, 우리도 태어나기 전에 하나님 아버지와 함께 살았다는 이야기를 나누세요."),
    ("말씀이 우리 가운데", "The Word among us",
     "예수님의 삶은 하나님 아버지에 대해 나에게 무엇을 ‘말해’ 주나요?",
     "예수님이 지으신 세상", "The world Jesus created",
     "예수님이 만드신 것 가운데 가장 좋아하는 것은 무엇인가요?",
     "밖을 걷거나 창밖을 보며 예수님이 지으신 것을 열 가지 찾아보세요."),
    ("어둠에 비치는 빛", "Light shining in darkness",
     "주님의 빛 덕분에 다시 길이 보였던 때는 언제인가요?",
     "예수님은 나의 빛", "Jesus is my light",
     "예수님은 어떤 점이 빛과 같으신가요?",
     "방을 어둡게 하고 손전등을 켜 본 뒤, 빛이 있어서 고마운 점을 말해 보세요."),
    ("하나님의 어린 양", "The Lamb of God",
     "‘세상 죄를 지고 가는 어린 양’이라는 말에서 나는 무엇을 느끼나요?",
     "빛을 노래해요", "Singing about the light",
     "예수님의 빛이 필요한 때는 언제인가요?",
     "‘주는 나의 빛’을 부르며 ‘빛’이 나올 때마다 예수님 그림을 가리켜 보세요."),
    ("와서 보라", "Come and see",
     "안드레는 가장 먼저 형제에게 달려갔습니다. 나는 누가 떠오르나요?",
     "친구를 데려온 사람들", "Bringing a friend to Jesus",
     "우리 가족은 누구 덕분에 예수님을 알게 되었나요?",
     "안드레와 시몬, 빌립과 나다나엘이 되어 “와서 보라”고 말해 보세요."),
    ("나를 이미 아시는 분", "He already knew me",
     "주님이 나를 이미 알고 계신다고 느낀 때가 있나요?",
     "좋은 것은 나누어요", "Sharing good things",
     "예수님에 대해 친구에게 알려 주고 싶은 것은 무엇인가요?",
     "예수님 그림을 숨기고, 찾은 사람이 다음 사람을 “와서 보라”로 초대하는 놀이를 해 보세요."),
])

# Monday: the premortal Savior.
w.follows(1, "adult", w.manual(1, None, "p_qDvka", "도입 · 어떻게 알아보았을까", "Introduction · How did they recognize Him?"),
          w.whole(1, "gs-john", "Guide to the Scriptures · John, Son of Zebedee"))
first = w.manual(1, "p_uAj5C", "p_cn84b", "태초에 하나님과 함께", "In the beginning with God")
word1 = w.part(1, "john1", None, "p5", "요한복음 1:1~5 · 태초에 계신 말씀", "John 1:1–5")
moses1, moses4 = w.whole(1, "moses1", "Moses 1:32–33"), w.whole(1, "moses4", "Moses 4:1–2")
w.follows(1, "adult", first, word1, moses1, moses4)
w.follows(1, "adult", w.manual(1, "p_oYeyA", "p_oYeyA", "창조주 예수 그리스도", "Jesus Christ, the Creator"),
          w.clip(1, "figure9", "우리의 집 (영어)", "Our Home"))
w.helps(1, None, "title2", "이번 주 한눈에 보기", "This week at a glance")
w.related(w.helps(1, "title_number3", "figure4_p1", "태초와 창조", "The beginning and the Creation"), word1)

# Tuesday: the Word made flesh.
word = w.manual(2, "p_ouG9R", "p_hqG4x", "말씀이신 예수 그리스도", "Jesus Christ is the Word")
flesh = w.part(2, "john1", "p14", "p18", "요한복음 1:14~18 · 육신이 되신 말씀", "John 1:14–18")
w.follows(2, "adult", word, flesh, w.whole(2, "bednar", "David A. Bednar · But We Heeded Them Not"))
w.related(word, word1)
w.manual(2, "p_sfR1C", "p_sfR1C", "예수 그리스도의 칭호", "Titles of Jesus Christ")
w.related(w.helps(2, "title_number2", "p3", "왜 ‘말씀’이라고 부를까", "Why He is called the Word"), word1)
w.related(w.helps(2, "title_number5", "p9", "은혜와 진리, 하나님을 본 사람", "Grace and truth; seeing God"), flesh)

# Wednesday: the true Light and power to become.
light = w.manual(3, "p_gxO4q", "p_qCaIZ", "빛이신 예수 그리스도", "Jesus Christ is the Light")
true = w.part(3, "john1", "p6", "p13", "요한복음 1:6~13 · 참 빛과 하나님의 자녀", "John 1:6–13")
w.follows(3, "adult", light, true)
w.related(light, word1, flesh)
w.follows(3, "adult", w.manual(3, "p_nybj2", "p_nybj2", "빛을 노래하는 찬송", "A hymn about light"),
          w.whole(3, "lead-light", "Hymn · Lead, Kindly Light"))
power = w.manual(3, "p_okX8n", "p_emXeY", "하나님의 자녀가 되는 권세", "Power to become children of God")
w.follows(3, "adult", power, w.whole(3, "rom8", "Romans 8:14–18"), w.whole(3, "mosiah5", "Mosiah 5:7–9"))
w.related(power, true)
w.follows(3, "adult", w.manual(3, "p_oTDzW", "p_xJDAP", "요한복음 1장의 진리 모으기", "Listing the truths of John 1"),
          w.whole(3, "jst-john1", "Joseph Smith Translation, John 1:1–14"))

# Thursday: the testimony of John the Baptist.
lamb = w.manual(4, "p_eaebT", "p_bq2aF", "하나님의 어린 양", "The Lamb of God")
baptist = w.part(4, "john1", "title3", "p34", "요한복음 1:19~34 · 침례 요한의 증언", "John 1:19–34")
w.follows(4, "adult", lamb, baptist, w.whole(4, "holland", "Jeffrey R. Holland · Behold the Lamb of God"))
w.related(w.helps(4, "title_number7", "p22", "일라이어스와 어린 양", "Elias and the Lamb of God"), baptist)

# Friday: the first disciples.
come = w.manual(5, "p_uYIyV", "p_b5WQj", "와서 보라는 권유", "The invitation to come and see")
andrew = w.part(5, "john1", "title5", "p42", "요한복음 1:35~42 · 안드레와 시몬", "John 1:35–42")
w.follows(5, "adult", come, andrew)
gong = w.whole(5, "gong", "Gerrit W. Gong · Good Shepherd, Lamb of God")
w.related(lamb, gong)
w.related(gong, lamb)
w.related(w.helps(5, "title_number11", "p24", "게바라는 새 이름", "The new name Cephas"), andrew)

# Saturday: Philip and Nathanael, and invitations of our own.
fig = w.part(6, "john1", "title6", None, "요한복음 1:43~51 · 빌립과 나다나엘", "John 1:43–51")
w.related(come, fig)
w.follows(6, "adult", w.manual(6, "p_xgshe", "p_eoVSs", "자연스럽게 권유하기", "Simple, natural invitations"),
          w.clip(6, "figure10", "와서 보라고 권유하기", "Inviting Others to Come and See"))
w.manual(6, "p_ezJmK", "p_nF5mM", "경전 도움말의 질문", "Questions for the Scripture Helps")
w.related(w.helps(6, "title_number12", None, "나사렛, 간사함이 없는 사람, 더 알아보기", "Nazareth, a man without guile, and more"), fig)

# Children and family course.
before = w.family(1, "p_lt9Pz", "p_cpX53", "태어나시기 전에 하나님 아버지와 함께", "Jesus lived with Heavenly Father before He was born")
w.related(before, word1, moses4)
w.related(w.family(2, "p_iq2V6", "p_iHHJR", "만물을 지으신 예수님", "Jesus Christ created all things"), word1)
mine = w.family(3, "p_mLZqU", "p_qx128", "나의 빛이신 예수님", "Jesus Christ is my light")
w.follows(3, "family", mine, w.whole(3, "ps27", "Psalm 27:1", "family"), w.whole(3, "mosiah16", "Mosiah 16:9", "family"),
          w.whole(3, "dc39", "Doctrine and Covenants 39:1–2", "family"))
w.related(mine, word1, true)
w.follows(4, "family", w.family(4, "p_oJDrg", "p_yaPi8", "빛을 노래하고 보여 주기", "Singing about and showing light"),
          w.whole(4, "my-light", "Hymn · The Lord Is My Light", "family"))
invite = w.family(5, "p_mCZ9r", "p_yp2xv", "예수님께 나아오도록 권유하기", "Inviting others to come unto Jesus Christ")
w.follows(5, "family", invite, w.whole(5, "story-come", "New Testament Stories · Come and See", "family"),
          w.clip(5, "figure11", "와서 보라", "Come and See", "family"))
w.related(invite, andrew, fig)
w.follows(6, "family", w.family(6, "p_xCMH7", "p_xCMH7", "“와서 보라” 놀이", "A “come and see” game"),
          w.whole(6, "stevenson", "Gary E. Stevenson · Love, Share, Invite", "family"))
w.follows(6, "family", w.family(6, "p_beGrF", "p_eJcC3", "좋은 것 나누기", "Sharing what we love"),
          w.clip(6, "figure12", "나눌 수 있는 좋은 일", "Good Things to Share", "family"))
w.clip(6, "img_njUyB", "예수 그리스도에 대해 알아보도록 권유할 수 있어요", "I can invite others to learn about Jesus Christ", "family", "activity")

w.write({"john1": 51}, "2026-12-27")
