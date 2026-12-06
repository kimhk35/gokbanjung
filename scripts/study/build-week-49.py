"""Build week 49 from the declared sources and the ignored official HTML cache."""

import sys

sys.dont_write_bytecode = True

from weekly_allocation import Week


def allocate(week):
    for details in [
        ("심판 속에 주시는 소망", "Hope amid warnings", "선지자의 경고 속에서 주님이 주시는 소망을 어디에서 찾을까요?",
         "베들레헴의 약속", "The promise of Bethlehem", "예수님의 탄생이 왜 기쁜 소식인가요?", "동방 박사의 이야기를 가족과 재연해요."),
        ("정의와 자비를 실천하기", "Act with justice and mercy", "오늘 누구에게 자비를 베풀고 어떻게 겸손히 행할 수 있을까요?",
         "성탄의 이야기를 나눠요", "Share the Christmas story", "예수님의 탄생을 누구에게 이야기하고 싶나요?", "성탄 이야기나 노래를 하나 골라 함께 읽거나 불러요."),
        ("환난 날의 피난처", "A refuge in trouble", "힘을 느끼기 어려울 때 주님의 선하심을 어떻게 기억할까요?",
         "예수님은 우리의 산성이세요", "Jesus is our refuge", "힘든 날에 예수님이 어떻게 도와주시나요?", "간단한 요새를 그리거나 만들고 구주의 도움을 이야기해요."),
        ("질문이 있을 때 주님을 신뢰하기", "Trust God with your questions", "답을 기다리는 중에 내가 할 수 있는 것은 무엇일까요?",
         "하나님은 약속을 지키세요", "God keeps His promises", "하나님의 약속을 기다린 경험이 있나요?", "기다림이 필요한 좋은 것을 생각하고 하나님의 약속을 나눠요."),
        ("어려움 속에서도 기뻐하기", "Rejoice even in hardship", "상황이 달라져도 기억하고 싶은 주님의 축복은 무엇인가요?",
         "예수님에 대해 나눠요", "Share what you know about Jesus", "누구에게 예수님에 대해 무엇을 나눌 수 있나요?", "예수님에 대한 그림이나 말씀을 모아 다른 사람에게 전할 것을 골라요."),
        ("겸손히 주님을 찾고 기뻐하기", "Seek the Lord and rejoice", "주님이 나와 함께 기뻐하신다는 것을 어떻게 느낄 수 있을까요?",
         "예수님은 우리와 함께 기뻐하세요", "Jesus rejoices with us", "예수님을 따르며 언제 기뻤나요?", "기쁨을 느낀 경험을 이야기하고 함께 노래하거나 활동 그림을 완성해요."),
        ("휴식과 밀린 분량 읽기", "Rest and catch up", "",
         "휴식과 밀린 분량 읽기", "Rest and catch up", "", ""),
    ]:
        week.add_day(*details, rest=len(week.days) == 6)

    def add(day, sid, track="adult", **kwargs):
        return week.add(day, track, sid, **kwargs)

    def manual(day, first, last, label, track="adult", **kwargs):
        prefix = "가족 교재 · " if track == "family" else "교재 · "
        return week.section(day, track, "manual", first, last, prefix + label, **kwargs)

    def helps(day, first, last, label):
        return week.section(day, "adult", "helps", first, last, "경전 도움말 · " + label)

    def child(day, first, last, label):
        return week.section(day, "family", "children", first, last, "어린이용 자료 · " + label)

    def verses(day, sid, numbers, label):
        return week.verses(day, "adult", sid, numbers, label)

    def remainder(day, sid, label):
        return week.verses(day, "adult", sid, (), label, remaining=True)

    # Monday: establish the source context and read Micah's opening warnings and promises.
    intro = manual(1, None, "p3", "도입과 네 선지자")
    week.follows(1, "adult", intro, *(add(1, "gs-" + book) for book in ("micah", "nahum", "habakkuk", "zephaniah")))
    helps(1, None, "p_wvYhn", "교재 배경과 미가 개관")
    for chapter in (1, 2, 3):
        add(1, f"micah{chapter}")
    temple = helps(1, "p_uA4Jl", "p_vkGou", "여호와의 전의 산")
    mic4_start = verses(1, "micah4", range(1, 4), "미가 4:1~3 · 주님의 산")
    week.follows(1, "adult", temple, mic4_start, add(1, "isa2", label="이사야 2:1~4"), add(1, "helps-isaiah"))
    grain = helps(1, "p_ic0ya", "p_aB88D", "타작마당에 모인 곡식 단")
    week.follows(1, "adult", grain, verses(1, "micah4", range(11, 14), "미가 4:11~13 · 타작마당"))
    remainder(1, "micah4", "미가 4장 · 평화와 회복의 나머지 범위")

    # Tuesday: Micah's core reading and the complete Renlund address stay together.
    just = manual(2, "title2", "p4", "주님이 우리에게 바라시는 것")
    mic6 = verses(2, "micah6", range(1, 9), "미가 6:1~8 · 정의와 인애")
    week.follows(2, "adult", just, mic6)
    renlund_intro = manual(2, "p5", "p5", "렌런드 장로의 말씀")
    renlund = add(2, "renlund")
    week.follows(2, "adult", renlund_intro, renlund)
    bethlehem = helps(2, "p_gL6zd", "p_nVDlZ", "베들레헴에서 나올 다스릴 자")
    mic5 = verses(2, "micah5", (2,), "미가 5:2 · 베들레헴의 예언")
    week.follows(2, "adult", bethlehem, mic5)
    remnant = helps(2, "p_iVVQV", "p_cIjHC", "야곱의 남은 자")
    remnant_verses = verses(2, "micah5", range(7, 16), "미가 5:7~15 · 야곱의 남은 자")
    week.follows(2, "adult", remnant, remnant_verses)
    remainder(2, "micah5", "미가 5장 · 이스라엘의 다스릴 자와 구원")
    mercy = helps(2, "p_tGXo3", "p_o56IG", "정의와 자비와 겸손")
    week.follows(2, "adult", mercy, add(2, "matt22", label="마태복음 22:35~40"))
    week.related(mercy, mic6, renlund)
    remainder(2, "micah6", "미가 6:9~16 · 주님의 경고")
    mic7 = add(2, "micah7")
    week.related(intro, mic7)
    renlund_menu = helps(2, "p_nHaLB", "p_rkCRU", "더 알아보기 · 정의와 자비")
    week.related(renlund_menu, renlund)

    # Wednesday: Nahum's reading follows its prompt, with one related conference address.
    refuge = manual(3, "figure2_p1", "p6", "주님은 강하고 자비로우시다")
    nahum = add(3, "nahum1")
    week.follows(3, "adult", refuge, nahum)
    jealous = helps(3, "p_jFePr", "p_bZuGV", "니느웨와 나훔의 배경")
    exodus_context = add(3, "helps-exodus")
    week.follows(3, "adult", jealous, exodus_context, add(3, "ex20", label="출애굽기 20:4~6"), add(3, "ex34", label="출애굽기 34:14"))
    add(3, "nahum2")
    add(3, "nahum3")
    cook_intro = helps(3, "p_h2McL", "p_h2McL", "더 알아보기 · 두려움 대신 신앙")
    week.follows(3, "adult", cook_intro, add(3, "cook"))
    media_intro = helps(3, "p_uES7C", "p_vtO6x", "미디어 · 베들레헴의 찬송")

    # Thursday: keep both Habakkuk comparisons in the order specified by the manual.
    question = manual(4, "scripture_title3", "p7", "하박국이 주님께 드린 질문")
    hab1a = verses(4, "habakkuk1", range(1, 5), "하박국 1:1~4 · 하박국의 질문")
    week.follows(4, "adult", question, hab1a,
                 verses(4, "mark4", (37, 38), "마가복음 4:37~38 · 폭풍 속에서"),
                 verses(4, "dc121", range(1, 7), "교리와 성약 121:1~6 · 감옥에서 드린 기도"))
    reply = manual(4, "p8", "p8", "주님의 대답과 기다림")
    hab1b = verses(4, "habakkuk1", range(5, 12), "하박국 1:5~11 · 주님의 대답")
    hab1c = verses(4, "habakkuk1", range(12, 18), "하박국 1:12~17 · 하박국의 두 번째 질문")
    hab2 = verses(4, "habakkuk2", range(1, 5), "하박국 2:1~4 · 기다리라는 약속")
    week.follows(4, "adult", reply, hab1b, hab1c, hab2,
                 verses(4, "mark4", (39, 40), "마가복음 4:39~40 · 바람과 바다를 꾸짖으시다"),
                 verses(4, "dc121", (7, 8), "교리와 성약 121:7~8 · 고난은 잠시뿐"),
                 week.media(4, "adult", "manual", "figure9", "영상 · 하나님이 우리를 들어올려 주실 것입니다", "video"))
    remainder(4, "habakkuk1", "하박국 1장 · 장 요약")
    hab_background = helps(4, "p_a36n2", "p_yfunI", "하박국의 배경과 믿음")
    week.related(hab_background, hab1a, hab1b, hab1c, hab2)
    uchtdorf_intro = helps(4, "p_yLEPr", "p_jIWcN", "더 알아보기 · 믿음으로 살아가기")
    week.follows(4, "adult", uchtdorf_intro, add(4, "uchtdorf"))

    # Friday: continue Habakkuk's prayer of trust, then follow the three named resources.
    praise = manual(5, "p9", "p9", "하박국의 믿음의 기도")
    hab3 = add(5, "habakkuk3")
    week.follows(5, "adult", praise, hab3)
    week.related(praise, hab1a, hab1b, hab1c)
    encouragement = manual(5, "p10", "p10", "어려울 때 읽고 부르는 자료")
    week.follows(5, "adult", encouragement, add(5, "gong"), add(5, "hymn"), add(5, "seeking-answers"))
    patience = manual(5, "figure3_p1", "figure3_p1", "인내하는 신앙")
    week.related(patience, hab2)
    hab2_other = remainder(5, "habakkuk2", "하박국 2:5~20 · 온 땅에 가득할 주님의 영광")
    week.related(intro, hab3)
    helps(5, "p_zJSWh", None, "이야기를 보여 주는 그림")

    # Saturday: keep the judgment and joy readings together; assign overlapping verses once.
    seek = manual(6, "scripture_title4", "p11", "겸손히 주님을 찾기",
                  note="스바냐 3:18~19는 같은 날의 ‘스바냐 3:14~20’에서 함께 읽을 수 있어요.")
    z1 = verses(6, "zephaniah1", (4, 5, 6, 12), "스바냐 1:4~6, 12 · 유다에 대한 경고")
    z2a = verses(6, "zephaniah2", (8, 10, 15), "스바냐 2:8, 10, 15 · 교만한 나라에 대한 경고")
    z3a = verses(6, "zephaniah3", range(1, 5), "스바냐 3:1~4 · 예루살렘의 잘못")
    z2b = verses(6, "zephaniah2", range(1, 4), "스바냐 2:1~3 · 겸손히 주님을 찾기")
    z3b = verses(6, "zephaniah3", (12, 13), "스바냐 3:12~13 · 남겨지는 겸손한 백성")
    week.follows(6, "adult", seek, z1, z2a, z3a, z2b, z3b)
    joy = manual(6, "scripture_title5", "p12", "주님은 백성과 함께 기뻐하신다")
    z3c = verses(6, "zephaniah3", range(14, 21), "스바냐 3:14~20 · 기뻐하시는 주님")
    nephi = add(6, "3ne17")
    week.follows(6, "adult", joy, z3c, nephi)
    week.related(seek, z3c)
    helps_menu = manual(6, "figure4_p1", "p_d4H1k", "추가 자료와 경전 도움말")
    stars = helps(6, "p_x9JKJ", "p_ffg9y", "스바냐의 배경과 하늘의 별 숭배")
    week.related(helps_menu, grain, remnant, stars)
    week.related(stars, z1)
    remainder(6, "zephaniah1", "스바냐 1장 · 주님의 날")
    remainder(6, "zephaniah2", "스바냐 2장 · 여러 나라에 대한 경고")
    remainder(6, "zephaniah3", "스바냐 3장 · 심판과 회복의 나머지 범위")

    family = "family"
    first = manual(1, "title8", "p13", "베들레헴에서 태어나실 예수님", family,
                   note="먼저 미가의 예언도 함께 보려면 연결된 미가 5:2를 여세요.")
    week.related(first, mic5)
    week.follows(1, family, first, add(1, "matt2", family, label="마태복음 2:1~6"))
    child(1, None, "p_m0lzU", "한 주 안내와 사무엘의 노래")
    add(1, "samuel-tells", family)
    birth = child(1, "p_mzWdH", "p_mzWdH", "아기 예수 색칠 활동")
    week.follows(1, family, birth, add(1, "jesus-birth-coloring", family))

    manual(2, "figure5_p1", "figure5_p1", "동방 박사 그림", family)
    show = child(2, "p_xXtFj", "p_xXtFj", "특별한 성탄절 공연")
    week.follows(2, family, show, add(2, "special-christmas-show", family))
    program = child(1, "p_urfx2", "p_urfx2", "그리스도를 기다리며")
    program_open = week.section(1, family, "waiting-for-christ", None, "p_ebZqR", "성탄절 프로그램 · 이사야의 예언")
    week.follows(1, family, program, program_open, add(1, "isa9", family, label="이사야 9:2, 6~7"))
    program_stars = week.section(1, family, "waiting-for-christ", "p_kHJdW", "p_vxH7o", "성탄절 프로그램 · 별빛의 노래")
    week.follows(1, family, program_stars, add(1, "stars-were-gleaming", family))
    program_birth = week.section(2, family, "waiting-for-christ", "p_hDHO4", "p_s4e5r", "성탄절 프로그램 · 베들레헴에서",
                                 note="월요일에 읽은 성탄절 프로그램을 두 번째 부분부터 이어 읽어요.")
    week.follows(2, family, program_birth, add(2, "luke2", family, label="누가복음 2:4~7"))
    program_close = week.section(2, family, "waiting-for-christ", "p_r9lM4", "p_qYFFW", "성탄절 프로그램 · 베들레헴 찬송")
    little_town = add(2, "o-little-town", family)
    week.follows(2, family, program_close, little_town)
    week.related(media_intro, little_town)
    program_final = week.section(2, family, "waiting-for-christ", "p_u5Dhk", None, "성탄절 프로그램 · 마무리")
    week.follows(2, family, program_final, add(2, "joy-to-the-world", family))

    fortress = manual(3, "scripture_title7", "p14", "환난 날의 산성", family,
                      note="기본 과정에 한 번 배정한 나훔 1장에서 7절을 함께 읽을 수 있어요.")
    week.related(fortress, nahum)
    light = child(3, "p_xn7Pj", "p_qYNFx", "구주의 빛을 나누기")
    week.follows(3, family, light, add(3, "sharing-jesus-light", family))

    promises = manual(4, "scripture_title8", "p15", "기다림과 하나님의 약속", family,
                      note="하박국 2:3은 연결된 기본 과정의 2:1~4에서 열 수 있어요.")
    week.related(promises, hab2)
    covenant = child(4, "p_arVm5", "p_t2YVR", "성약이란 무엇인가요?")
    week.follows(4, family, covenant, add(4, "what-are-covenants", family))
    vocabulary = child(4, "p_eQH53", "p_eQH53", "나의 복음 용어")
    week.follows(4, family, vocabulary, add(4, "gospel-words", family))

    knowledge = manual(5, "scripture_title9", "p16", "예수님에 대한 지식으로 채우기", family,
                       note="하박국 2:14는 같은 날 기본 과정의 관련 항목에서 찾을 수 있어요.")
    week.related(knowledge, hab2_other)
    map_intro = manual(5, "p17", "p17", "세계 지도와 복음을 나누는 노래", family)
    week.follows(5, family, map_intro, add(5, "world-map", family), add(5, "song-army-of-helaman", family))
    serve = child(5, "p_usiuZ", "p_v1MFA", "주 섬기라")
    week.follows(5, family, serve, add(5, "called-to-serve", family))
    fish = child(5, "p_qY6MY", "p_qY6MY", "사람을 낚는 어부")
    week.follows(5, family, fish, add(5, "fishers-of-men-coloring", family))

    family_joy = manual(6, "scripture_title10", "figure6_p1", "구주와 함께 기뻐하기", family,
                        note="스바냐 3:14~20은 같은 날 기본 과정의 연결된 항목에서 읽을 수 있어요.")
    week.related(family_joy, z3c)
    friends = child(6, "p_l7gY4", "p_j1CyP", "사람들을 예수님께 더 가까이")
    week.follows(6, family, friends, add(6, "bring-others-closer", family))
    week.section(6, family, "children", "p_skUIO", "p_skUIO", "영상 · 예수 그리스도를 따름", kind="video")
    manual(6, "figure7_figure1_p1", "figure7_figure1_p1", "예수님과 어린이 그림", family)
    week.media(6, family, "manual", "figure7_img2", "활동지 · 너희는 여호와를 찾으라", "activity")

    expected = dict(micah1=16, micah2=13, micah3=12, micah4=13, micah5=15, micah6=16, micah7=20,
                    nahum1=15, nahum2=13, nahum3=19, habakkuk1=17, habakkuk2=20, habakkuk3=19,
                    zephaniah1=18, zephaniah2=15, zephaniah3=20)
    talks = {source for source, entry in week.entries.items() if "/general-conference/" in entry["path"]} | {"uchtdorf"}
    for day in week.days:
        planned = {task["sourceId"] for track in ("adult", "family") for task in day[track + "Tasks"]} & talks
        assert len(planned) <= 2, (day["day"], sorted(planned))
    week.finish(expected)


if __name__ == "__main__":
    allocate(Week(49, "2026-11-30/2026-12-06", extra_media={"manual": ("figure9", "figure7_img2")}))
