// Three regions. Same eight people, same beats — but Vietnamese has no neutral "I" and no
// neutral "you", so every line you speak declares where you sit in this family. The correct
// word is not the same in the north and the south, which is the trap.

// What you must call yourself to each person. In the south "con" reaches up to grandparents;
// in the north and centre it stops at your parents and "cháu" takes over.
const SELF = {
  bac:   { me: 'con', ba: 'cháu', ong: 'cháu', di: 'cháu', cau: 'cháu', linh: 'em', na: 'chị', altar: 'con' },
  trung: { me: 'con', ba: 'cháu', ong: 'cháu', di: 'cháu', cau: 'cháu', linh: 'em', na: 'chị', altar: 'con' },
  nam:   { me: 'con', ba: 'con',  ong: 'con',  di: 'cháu', cau: 'cháu', linh: 'em', na: 'chị', altar: 'con' }
};
// What they call you. The four selves you are asked to be tonight.
const CALLS = { me: 'con', ba: 'cháu', ong: 'cháu', di: 'cháu', cau: 'cháu', linh: 'em', na: 'chị' };
const SELVES = ['con', 'cháu', 'em', 'chị'];
const PRON_EN = {
  con: 'child, to a parent', 'cháu': 'grandchild or niece, to an elder', em: 'the younger one',
  'chị': 'the older sister, to a child', 'tôi': 'the textbook I', 'mình': 'the I you use with friends'
};
const SELF_EN = {
  con: 'child — to a parent',
  'cháu': 'grandchild, niece — to an elder',
  em: 'the younger one — to someone older',
  'chị': 'the older sister — to a child'
};
// Why a wrong word is wrong. Never shown as a scolding; used for the half-beat correction.
const WRONG = {
  'tôi': 'the textbook I. Correct Vietnamese, and nobody in a family says it.',
  'mình': 'the I you use with friends.',
  'con': 'reaches your parents. In this house it does not reach further.',
  'cháu': 'the word the north uses here. This house says con.',
  'em': 'makes you the younger one.',
  'chị': 'makes you the older one.'
};


// English for every reply, by person and beat. The beats are the same in all three regions,
// so one table serves them: only the dialect words change, not what you are saying.
const REPLY_EN = {
  me: [["Yes, I've eaten.", "I've eaten."],
       ['I can cook for myself.', 'I can cook for myself.'],
       ['Of course, I can eat it.', "It's been a long time since I had it."],
       ['Yes.', 'Have you eaten? I\u2019ll wait for you.']],
  ba: [["No, it's me, Grandma.", "No, it's me, Grandma."],
       ["Yes, it's me.", "Yes, I'm coming over."],
       ["I'm not cold.", 'A bit cold. Let me sit next to you.'],
       ['No, Grandma, you lie down.', 'Yes, thank you, Grandma.'],
       ['Thank you, Grandma.']],
  ong: [['(take the cup)', '(wait)'],
        ["Yes, I'll sit here, Grandpa.", "Yes, I'll sit."],
        ['(stay)'],
        ['Yes, I came back.', "I'm sorry, Grandpa."],
        ['Thank you, Grandpa.']],
  di: [['Yes, I know.', 'I know.'],
       ["I don't know yet.", "Probably a long way off \u2014 I'm still studying."],
       ["I'm full already.", 'Yes.']],
  cau: [['It costs a fair bit. I spend very little.', '(laugh)'],
        ["All in good time. I haven't thought about it.", "I haven't thought about it."],
        ['Yes, Uncle!', '(raise the glass)']],
  linh: [['Yes, I just got here.', 'Yes, I just got here.'],
         ['I can speak Vietnamese.', 'Thanks.'],
         ['I know.', 'I do call her…'],
         ['Okay.', "I'll come down in a bit."]],
  na: [["I don't have any small notes yet.", "I don't have any small notes yet."],
       ['I come from very far away.', "I'm from Singapore."],
       ["It's a six-hour flight.", 'Very far.']],
  altar: [['(bow)'], ['(stand)'], ['(put the incense in the bowl)']]
};
const replyEn = (id, beat, i) => ((REPLY_EN[id] || [])[beat] || [])[i] || '';

const ALTAR_BEATS = [
  { vi: '(thắp nhang)', en: '(You light three sticks of incense and raise them to your forehead.)', replies: [{ t: '(bow)' }] },
  { vi: '…', en: '(Nobody says anything. The smoke bends toward the doorway.)', replies: [{ t: '(stand)' }] },
  { vi: '…', en: '(You have not been here for four years. There is no form of words for that.)', replies: [{ t: '(put the incense in the bowl)' }] }
];


// The same eighteen lines in English. Shown a beat after the Vietnamese, dimmer.
const AFTER_EN = [
  'Let me wash up, Mum.', 'No. You have work tomorrow.', "I'm not tired.",
  "Wrap these last cakes for Tú — he's coming over tomorrow.",
  "Only wrap a couple. He doesn't eat them.", 'He does. Last year he ate a whole plate.',
  'Last year that was me.', '(laughs)', 'You cheeky thing.',
  'What time is it?', 'Nearly six.', 'Mm.',
  'Go and lie down. I will clear up.',
  "She's gone, then?", 'Early this morning. She starts back at university tomorrow.', '…',
  'When you call tomorrow, tell her to eat properly.', 'Yes.'
];

const DIALECTS = {
  bac: {
    label: 'Miền Bắc', place: 'Hà Nội', sub: 'Peach blossom, bánh chưng, canh măng',
    envelope: 'Mừng tuổi', flower: 'hoa đào',
    cast: {
      me: { name: 'Mẹ', rel: 'Mother · at the stove', room: 'Bếp',
        stay: 'She puts a second bowl in front of you without asking and goes back to the stove. You eat it while she works. Neither of you says anything for a while.',
        beats: [
          { vi: 'Con ăn cơm chưa?', en: 'Have you eaten yet?', replies: [
            { t: 'Dạ, {p} ăn rồi.', p: 'con' }, { t: '{p} ăn rồi.', p: 'tôi' }] },
          { vi: 'Gầy thế. Bên ấy không ai nấu cho con à?', en: 'So thin. Nobody cooks for you over there?', replies: [
            { t: '{p} tự nấu được mà.', p: 'con' }, { t: '{p} tự nấu được mà.', p: 'cháu' }] },
          { vi: 'Mẹ ngâm măng từ hai ba tháng Chạp. Con ăn được không?', en: 'I put the bamboo in to soak on the twenty-third. Can you still eat it?', replies: [
            { t: 'Được chứ mẹ, {p} ăn được.', p: 'con' }, { t: 'Lâu rồi {p} không ăn.', p: 'con' }] },
          { vi: 'Ăn đi. Nóng.', en: 'Eat. It is hot.', replies: [
            { t: 'Dạ.', p: null }, { t: 'Mẹ ăn chưa? {p} đợi mẹ.', p: 'con' }] } ] },

      ba: { name: 'Bà', rel: 'Grandmother · resting', room: 'Buồng', lixi: true,
        stay: 'She keeps hold of your wrist. Her thumb goes back and forward over the back of your hand. She does not ask you anything else.',
        beats: [
          { vi: 'Linh đấy à?', en: 'Is that you, Linh?', replies: [
            { t: 'Không ạ, {p} đây bà.', p: 'cháu' }, { t: 'Không ạ, {p} đây bà.', p: 'con' }] },
          { vi: 'À… cháu đấy à. Lại đây bà xem nào.', en: 'Ah… it is you. Come here, let me look at you.', replies: [
            { t: 'Dạ, {p} đây.', p: 'cháu' }, { t: 'Vâng, {p} đến đây.', p: 'tôi' }] },
          { vi: 'Cháu có rét không?', en: 'Are you cold?', replies: [
            { t: '{p} không rét ạ.', p: 'cháu' }, { t: 'Hơi rét bà ạ, {p} ngồi gần bà nhé.', p: 'cháu' }] },
          { vi: 'Để bà lấy chăn.', en: 'Let me get you a blanket.', replies: [
            { t: 'Thôi bà, bà nằm đi ạ.', p: null }, { t: 'Dạ, {p} cảm ơn bà.', p: 'cháu' }] },
          { vi: '(bà dúi vào tay cháu cái phong bao)', en: '(She presses an envelope into your hand, and then holds on to your wrist.)', replies: [
            { t: '{p} cảm ơn bà.', p: 'cháu' }] } ] },

      ong: { name: 'Ông', rel: 'Grandfather · at the altar', room: 'Phòng khách', lixi: true,
        stay: 'He refills your cup before his own. Then he refills it again. The incense goes down about a centimetre. He does not look up and he does not ask you to leave.',
        beats: [
          { vi: '…', en: '(He pours you tea. He does not look up.)', replies: [{ t: '(take the cup)' }, { t: '(wait)' }] },
          { vi: 'Ngồi xuống.', en: 'Sit down.', replies: [
            { t: 'Dạ, {p} ngồi đây ông nhé.', p: 'cháu' }, { t: 'Vâng, {p} ngồi.', p: 'tôi' }] },
          { vi: '…', en: '(Nothing. Somebody laughs in the kitchen.)', replies: [{ t: '(stay)' }] },
          { vi: 'Năm nay cháu về.', en: 'This year you came back.', replies: [
            { t: 'Vâng, {p} về ạ.', p: 'cháu' }, { t: '{p} xin lỗi ông.', p: 'cháu' }] },
          { vi: '(ông đưa phong bao)', en: '(He puts a red envelope in your hand and turns back to the altar.)', replies: [
            { t: '{p} cảm ơn ông.', p: 'cháu' }] } ] },

      di: { name: 'Cô Lan', rel: 'Aunt · wrapping bánh chưng', room: 'Bếp', lixi: true,
        stay: 'She puts a leaf in your hands and shows you the fold, twice, slowly. Yours comes out crooked. She unties it and gives it back to you.',
        beats: [
          { vi: 'Cái Linh nó vừa mua nhà cho mẹ nó đấy.', en: 'Linh just bought her mother a house, you know.', replies: [
            { t: 'Dạ {p} biết ạ.', p: 'cháu' }, { t: '{p} biết rồi.', p: 'tôi' }] },
          { vi: 'Còn cháu? Học xong rồi về hẳn chứ?', en: 'And you? Once you finish, you will come back for good, won\u2019t you?', replies: [
            { t: '{p} chưa biết ạ.', p: 'cháu' }, { t: 'Chắc còn lâu cô ạ, {p} còn đi học.', p: 'con' }] },
          { vi: 'Ăn đi. Ăn nữa đi.', en: 'Eat. Eat more.', replies: [
            { t: '{p} no rồi ạ.', p: 'cháu' }, { t: 'Dạ.', p: null }] } ] },

      cau: { name: 'Chú Hùng', rel: 'Uncle · third beer', room: 'Phòng khách', lixi: true,
        stay: 'He stops asking questions. He tells you about the bus route they changed, and the neighbour who sold his land, and a man you have never met who died in August.',
        beats: [
          { vi: 'Học bên ấy tốn bao nhiêu? Đô à?', en: 'What does it cost to study over there? In dollars?', replies: [
            { t: 'Cũng tốn chú ạ, {p} tiêu ít.', p: 'cháu' }, { t: '(laugh)', p: null }] },
          { vi: 'Bao giờ cho chú ăn cỗ cưới?', en: 'When do I get to eat at your wedding?', replies: [
            { t: 'Từ từ chú ạ, {p} chưa tính.', p: 'cháu' }, { t: '{p} chưa tính đâu.', p: 'mình' }] },
          { vi: 'Trăm phần trăm!', en: 'Bottoms up!', replies: [
            { t: 'Dạ chú!', p: null }, { t: '(raise the glass)', p: null }] } ] },

      linh: { name: 'Linh', rel: 'Cousin · a year older · stayed', room: 'Hiên',
        stay: 'She stops translating. She talks at her own speed, about her job and her mother and a man she is not going to marry, and you catch most of it.',
        beats: [
          { vi: 'Em về rồi đấy à.', en: 'You are back.', replies: [
            { t: 'Vâng, {p} vừa đến.', p: 'em' }, { t: 'Vâng, {p} vừa đến.', p: 'chị' }] },
          { vi: "It's fine, we can speak English.", en: '(She switches, without being asked.)', replies: [
            { t: '{p} nói tiếng Việt được mà.', p: 'em' }, { t: 'Thanks.', p: null }] },
          { vi: 'Bà hỏi em suốt. Tuần nào cũng hỏi.', en: 'Grandma asks about you constantly. Every single week.', replies: [
            { t: '{p} biết.', p: 'em' }, { t: '{p} có gọi mà…', p: 'em' }] },
          { vi: 'Em xuống bếp giúp mẹ em đi.', en: 'Go and help your mum in the kitchen.', replies: [
            { t: 'Vâng.', p: null }, { t: 'Lát nữa {p} xuống.', p: 'em' }] } ] },

      na: { name: 'Bé Bông', rel: 'Cousin · six years old', room: 'Sân',
        stay: 'She shows you a game with two stones and a bottle cap. The rules change every time you are about to win. You lose for a long time.',
        beats: [
          { vi: 'Mừng tuổi! Mừng tuổi cháu đi!', en: 'Lucky money! Give me lucky money!', replies: [
            { t: '{p} chưa có tiền lẻ.', p: 'chị' }, { t: '{p} chưa có tiền lẻ.', p: 'cháu' }] },
          { vi: 'Chị ở đâu đến thế?', en: 'Where did you come from?', replies: [
            { t: '{p} ở xa lắm.', p: 'chị' }, { t: '{p} ở Singapore.', p: 'tôi' }] },
          { vi: 'Xa là xa bao nhiêu ạ?', en: 'How far is far?', replies: [
            { t: '{p} bay sáu tiếng.', p: 'chị' }, { t: 'Xa lắm.', p: null }] } ] }
    },
    // After you have gone. No subtitles anywhere in this scene.
    after: [
      ['Linh', 'Mẹ để con rửa cho.'], ['Mẹ', 'Thôi. Mai con còn đi làm.'], ['Linh', 'Con không mệt.'],
      ['Cô Lan', 'Còn mấy cái bánh này gói lại cho thằng Tú mai nó sang.'],
      ['Mẹ', 'Gói đôi cái thôi. Nó có ăn đâu.'], ['Cô Lan', 'Nó ăn đấy. Năm ngoái nó ăn hết cả đĩa.'],
      ['Linh', 'Năm ngoái là con ăn.'], ['Cô Lan', '(cười)'], ['Mẹ', 'Cha bố cô.'],
      ['Ông', 'Mấy giờ rồi?'], ['Linh', 'Gần sáu giờ rồi ông ạ.'], ['Ông', 'Ừ.'],
      ['Mẹ', 'Ông đi nằm đi. Để đấy con dọn.'],
      ['Cô Lan', 'Nó đi rồi à?'], ['Mẹ', 'Đi từ sớm. Mai nó vào học rồi.'], ['Cô Lan', '…'],
      ['Mẹ', 'Mai gọi điện thì bảo nó ăn uống cẩn thận.'], ['Linh', 'Vâng.']
    ]
  },

  trung: {
    label: 'Miền Trung', place: 'Huế', sub: 'Apricot blossom, bánh tét, thịt ngâm mắm',
    envelope: 'Lì xì', flower: 'hoa mai',
    cast: {
      me: { name: 'Mạ', rel: 'Mother · at the stove', room: 'Bếp',
        stay: 'She puts a second bowl in front of you without asking and goes back to the stove. You eat it while she works. Neither of you says anything for a while.',
        beats: [
          { vi: 'Con ăn cơm chưa?', en: 'Have you eaten yet?', replies: [
            { t: 'Dạ, {p} ăn rồi.', p: 'con' }, { t: '{p} ăn rồi.', p: 'tôi' }] },
          { vi: 'Ốm rứa. Bên nớ không ai nấu cho con à?', en: 'So thin. Nobody cooks for you over there?', replies: [
            { t: '{p} tự nấu được mà.', p: 'con' }, { t: '{p} tự nấu được mà.', p: 'cháu' }] },
          { vi: 'Mạ ngâm thịt từ hai ba tháng Chạp. Con ăn được không?', en: 'I put the meat in to steep on the twenty-third. Can you still eat it?', replies: [
            { t: 'Được chơ mạ, {p} ăn được.', p: 'con' }, { t: 'Lâu rồi {p} không ăn.', p: 'con' }] },
          { vi: 'Ăn đi. Nóng.', en: 'Eat. It is hot.', replies: [
            { t: 'Dạ.', p: null }, { t: 'Mạ ăn chưa? {p} đợi mạ.', p: 'con' }] } ] },

      ba: { name: 'Mệ', rel: 'Grandmother · resting', room: 'Buồng', lixi: true,
        stay: 'She keeps hold of your wrist. Her thumb goes back and forward over the back of your hand. She does not ask you anything else.',
        beats: [
          { vi: 'Con Linh đó hả?', en: 'Is that you, Linh?', replies: [
            { t: 'Dạ không, {p} đây mệ.', p: 'cháu' }, { t: 'Dạ không, {p} đây mệ.', p: 'con' }] },
          { vi: 'À… cháu đó hả. Lại đây mệ coi nờ.', en: 'Ah… it is you. Come here, let me look at you.', replies: [
            { t: 'Dạ, {p} đây.', p: 'cháu' }, { t: 'Dạ, {p} đến đây.', p: 'tôi' }] },
          { vi: 'Cháu có lạnh không?', en: 'Are you cold?', replies: [
            { t: '{p} không lạnh mô.', p: 'cháu' }, { t: 'Hơi lạnh mệ ơi, {p} ngồi gần mệ hí.', p: 'cháu' }] },
          { vi: 'Để mệ lấy cái mền.', en: 'Let me get you a blanket.', replies: [
            { t: 'Thôi mệ, mệ nằm đi.', p: null }, { t: 'Dạ, {p} cảm ơn mệ.', p: 'cháu' }] },
          { vi: '(mệ dúi vô tay cháu cái bao lì xì)', en: '(She presses an envelope into your hand, and then holds on to your wrist.)', replies: [
            { t: '{p} cảm ơn mệ.', p: 'cháu' }] } ] },

      ong: { name: 'Ông', rel: 'Grandfather · at the altar', room: 'Phòng khách', lixi: true,
        stay: 'He refills your cup before his own. Then he refills it again. The incense goes down about a centimetre. He does not look up and he does not ask you to leave.',
        beats: [
          { vi: '…', en: '(He pours you tea. He does not look up.)', replies: [{ t: '(take the cup)' }, { t: '(wait)' }] },
          { vi: 'Ngồi xuống.', en: 'Sit down.', replies: [
            { t: 'Dạ, {p} ngồi đây ông hí.', p: 'cháu' }, { t: 'Dạ, {p} ngồi.', p: 'tôi' }] },
          { vi: '…', en: '(Nothing. Somebody laughs in the kitchen.)', replies: [{ t: '(stay)' }] },
          { vi: 'Năm ni cháu về.', en: 'This year you came back.', replies: [
            { t: 'Dạ, {p} về.', p: 'cháu' }, { t: '{p} xin lỗi ông.', p: 'cháu' }] },
          { vi: '(ông đưa bao lì xì)', en: '(He puts a red envelope in your hand and turns back to the altar.)', replies: [
            { t: '{p} cảm ơn ông.', p: 'cháu' }] } ] },

      di: { name: 'O Hoa', rel: 'Aunt · wrapping bánh tét', room: 'Bếp', lixi: true,
        stay: 'She puts a leaf in your hands and shows you the fold, twice, slowly. Yours comes out crooked. She unties it and gives it back to you.',
        beats: [
          { vi: 'Con Linh hắn mới mua nhà cho mạ hắn đó.', en: 'Linh just bought her mother a house, you know.', replies: [
            { t: 'Dạ {p} biết.', p: 'cháu' }, { t: '{p} biết rồi.', p: 'tôi' }] },
          { vi: 'Còn cháu? Học xong rồi về hẳn chơ?', en: 'And you? Once you finish, you will come back for good, won\u2019t you?', replies: [
            { t: '{p} chưa biết nữa o.', p: 'cháu' }, { t: 'Chắc còn lâu o ơi, {p} còn đi học.', p: 'con' }] },
          { vi: 'Ăn đi. Ăn nữa đi.', en: 'Eat. Eat more.', replies: [
            { t: '{p} no rồi o.', p: 'cháu' }, { t: 'Dạ.', p: null }] } ] },

      cau: { name: 'Cậu Tư', rel: 'Uncle · third beer', room: 'Phòng khách', lixi: true,
        stay: 'He stops asking questions. He tells you about the bus route they changed, and the neighbour who sold his land, and a man you have never met who died in August.',
        beats: [
          { vi: 'Học bên nớ tốn bao nhiêu? Đô hả?', en: 'What does it cost to study over there? In dollars?', replies: [
            { t: 'Cũng tốn cậu ơi, {p} tiêu ít.', p: 'cháu' }, { t: '(laugh)', p: null }] },
          { vi: 'Khi mô cho cậu ăn cỗ cưới?', en: 'When do I get to eat at your wedding?', replies: [
            { t: 'Từ từ cậu ơi, {p} chưa tính.', p: 'cháu' }, { t: '{p} chưa tính mô.', p: 'mình' }] },
          { vi: 'Trăm phần trăm!', en: 'Bottoms up!', replies: [
            { t: 'Dạ cậu!', p: null }, { t: '(raise the glass)', p: null }] } ] },

      linh: { name: 'Linh', rel: 'Cousin · a year older · stayed', room: 'Hiên',
        stay: 'She stops translating. She talks at her own speed, about her job and her mother and a man she is not going to marry, and you catch most of it.',
        beats: [
          { vi: 'Em về rồi hả.', en: 'You are back.', replies: [
            { t: 'Dạ, {p} mới tới.', p: 'em' }, { t: 'Dạ, {p} mới tới.', p: 'chị' }] },
          { vi: "It's fine, we can speak English.", en: '(She switches, without being asked.)', replies: [
            { t: '{p} nói tiếng Việt được mà.', p: 'em' }, { t: 'Thanks.', p: null }] },
          { vi: 'Mệ hỏi em hoài. Tuần mô cũng hỏi.', en: 'Grandma asks about you constantly. Every single week.', replies: [
            { t: '{p} biết.', p: 'em' }, { t: '{p} có gọi mà…', p: 'em' }] },
          { vi: 'Em xuống bếp phụ mạ em đi.', en: 'Go and help your mum in the kitchen.', replies: [
            { t: 'Dạ.', p: null }, { t: 'Chút nữa {p} xuống.', p: 'em' }] } ] },

      na: { name: 'Bé Cu', rel: 'Cousin · six years old', room: 'Sân',
        stay: 'He shows you a game with two stones and a bottle cap. The rules change every time you are about to win. You lose for a long time.',
        beats: [
          { vi: 'Lì xì! Lì xì cho cháu đi!', en: 'Lucky money! Give me lucky money!', replies: [
            { t: '{p} chưa có tiền lẻ.', p: 'chị' }, { t: '{p} chưa có tiền lẻ.', p: 'cháu' }] },
          { vi: 'Chị ở mô tới rứa?', en: 'Where did you come from?', replies: [
            { t: '{p} ở xa lắm.', p: 'chị' }, { t: '{p} ở Singapore.', p: 'tôi' }] },
          { vi: 'Xa là xa bao nhiêu ạ?', en: 'How far is far?', replies: [
            { t: '{p} bay sáu tiếng.', p: 'chị' }, { t: 'Xa lắm.', p: null }] } ] }
    },
    after: [
      ['Linh', 'Mạ để con rửa cho.'], ['Mạ', 'Thôi. Mai con còn đi làm.'], ['Linh', 'Con không mệt mô.'],
      ['O Hoa', 'Còn mấy đòn bánh ni gói lại cho thằng Tú mai hắn qua.'],
      ['Mạ', 'Gói đôi đòn thôi. Hắn có ăn mô.'], ['O Hoa', 'Hắn ăn đó. Năm ngoái hắn ăn hết cả dĩa.'],
      ['Linh', 'Năm ngoái là con ăn.'], ['O Hoa', '(cười)'], ['Mạ', 'Cái con ni.'],
      ['Ông', 'Mấy giờ rồi?'], ['Linh', 'Gần sáu giờ rồi ông.'], ['Ông', 'Ừ.'],
      ['Mạ', 'Ông đi nằm đi. Để đó con dọn.'],
      ['O Hoa', 'Hắn đi rồi hả?'], ['Mạ', 'Đi từ sớm. Mai hắn vô học rồi.'], ['O Hoa', '…'],
      ['Mạ', 'Mai gọi điện thì biểu hắn ăn uống cẩn thận.'], ['Linh', 'Dạ.']
    ]
  },

  nam: {
    label: 'Miền Nam', place: 'Sài Gòn', sub: 'Apricot blossom, bánh tét, canh khổ qua',
    envelope: 'Lì xì', flower: 'hoa mai',
    cast: {
      me: { name: 'Má', rel: 'Mother · at the stove', room: 'Bếp',
        stay: 'She puts a second bowl in front of you without asking and goes back to the stove. You eat it while she works. Neither of you says anything for a while.',
        beats: [
          { vi: 'Con ăn cơm chưa?', en: 'Have you eaten yet?', replies: [
            { t: 'Dạ, {p} ăn rồi.', p: 'con' }, { t: '{p} ăn rồi.', p: 'tôi' }] },
          { vi: 'Ốm nhom. Bên đó hông ai nấu cho con hả?', en: 'So thin. Nobody cooks for you over there?', replies: [
            { t: '{p} tự nấu được mà.', p: 'con' }, { t: '{p} tự nấu được mà.', p: 'cháu' }] },
          { vi: 'Má nấu canh khổ qua đó. Con ăn được hông?', en: 'I made canh khổ qua. Can you still eat it?', replies: [
            { t: 'Được chớ má, {p} ăn được.', p: 'con' }, { t: 'Lâu rồi {p} hông ăn.', p: 'con' }] },
          { vi: 'Ăn đi. Nóng.', en: 'Eat. It is hot.', replies: [
            { t: 'Dạ.', p: null }, { t: 'Má ăn chưa? {p} đợi má.', p: 'con' }] } ] },

      ba: { name: 'Bà ngoại', rel: 'Grandmother · resting', room: 'Buồng', lixi: true,
        stay: 'She keeps hold of your wrist. Her thumb goes back and forward over the back of your hand. She does not ask you anything else.',
        beats: [
          { vi: 'Con Linh đó hả?', en: 'Is that you, Linh?', replies: [
            { t: 'Dạ hông, {p} nè ngoại.', p: 'con' }, { t: 'Dạ hông, {p} nè ngoại.', p: 'cháu' }] },
          { vi: 'À… con đó hả. Lại đây ngoại coi.', en: 'Ah… it is you. Come here, let me look at you.', replies: [
            { t: 'Dạ, {p} nè.', p: 'con' }, { t: 'Dạ, {p} tới đây.', p: 'tôi' }] },
          { vi: 'Con có lạnh hông?', en: 'Are you cold?', replies: [
            { t: '{p} hông lạnh đâu ngoại.', p: 'con' }, { t: 'Hơi lạnh ngoại, {p} ngồi gần ngoại nghen.', p: 'con' }] },
          { vi: 'Để ngoại lấy cái mền.', en: 'Let me get you a blanket.', replies: [
            { t: 'Thôi ngoại, ngoại nằm đi.', p: null }, { t: 'Dạ, {p} cảm ơn ngoại.', p: 'con' }] },
          { vi: '(ngoại dúi vô tay con cái bao lì xì)', en: '(She presses an envelope into your hand, and then holds on to your wrist.)', replies: [
            { t: '{p} cảm ơn ngoại.', p: 'con' }] } ] },

      ong: { name: 'Ông ngoại', rel: 'Grandfather · at the altar', room: 'Phòng khách', lixi: true,
        stay: 'He refills your cup before his own. Then he refills it again. The incense goes down about a centimetre. He does not look up and he does not ask you to leave.',
        beats: [
          { vi: '…', en: '(He pours you tea. He does not look up.)', replies: [{ t: '(take the cup)' }, { t: '(wait)' }] },
          { vi: 'Ngồi xuống.', en: 'Sit down.', replies: [
            { t: 'Dạ, {p} ngồi đây ngoại nghen.', p: 'con' }, { t: 'Dạ, {p} ngồi.', p: 'tôi' }] },
          { vi: '…', en: '(Nothing. Somebody laughs in the kitchen.)', replies: [{ t: '(stay)' }] },
          { vi: 'Năm nay con về.', en: 'This year you came back.', replies: [
            { t: 'Dạ, {p} về.', p: 'con' }, { t: '{p} xin lỗi ngoại.', p: 'con' }] },
          { vi: '(ông đưa bao lì xì)', en: '(He puts a red envelope in your hand and turns back to the altar.)', replies: [
            { t: '{p} cảm ơn ngoại.', p: 'con' }] } ] },

      di: { name: 'Dì Ba', rel: 'Aunt · wrapping bánh tét', room: 'Bếp', lixi: true,
        stay: 'She puts a leaf in your hands and shows you the fold, twice, slowly. Yours comes out crooked. She unties it and gives it back to you.',
        beats: [
          { vi: 'Con Linh nó mới mua nhà cho má nó đó.', en: 'Linh just bought her mother a house, you know.', replies: [
            { t: 'Dạ {p} biết.', p: 'cháu' }, { t: '{p} biết rồi.', p: 'tôi' }] },
          { vi: 'Còn con? Học xong rồi về luôn hả?', en: 'And you? Once you finish, you will come back for good, won\u2019t you?', replies: [
            { t: '{p} chưa biết nữa dì.', p: 'cháu' }, { t: 'Chắc còn lâu dì, {p} còn đi học.', p: 'em' }] },
          { vi: 'Ăn đi. Ăn nữa đi.', en: 'Eat. Eat more.', replies: [
            { t: '{p} no rồi dì.', p: 'cháu' }, { t: 'Dạ.', p: null }] } ] },

      cau: { name: 'Cậu Tư', rel: 'Uncle · third beer', room: 'Phòng khách', lixi: true,
        stay: 'He stops asking questions. He tells you about the bus route they changed, and the neighbour who sold his land, and a man you have never met who died in August.',
        beats: [
          { vi: 'Học bên đó tốn nhiêu? Đô hả?', en: 'What does it cost to study over there? In dollars?', replies: [
            { t: 'Cũng tốn cậu, {p} xài ít.', p: 'cháu' }, { t: '(laugh)', p: null }] },
          { vi: 'Chừng nào cho cậu ăn đám cưới?', en: 'When do I get to eat at your wedding?', replies: [
            { t: 'Từ từ cậu, {p} chưa tính.', p: 'cháu' }, { t: '{p} chưa tính đâu.', p: 'mình' }] },
          { vi: 'Dô! Trăm phần trăm!', en: 'Bottoms up!', replies: [
            { t: 'Dạ cậu!', p: null }, { t: '(raise the glass)', p: null }] } ] },

      linh: { name: 'Linh', rel: 'Cousin · a year older · stayed', room: 'Hiên',
        stay: 'She stops translating. She talks at her own speed, about her job and her mother and a man she is not going to marry, and you catch most of it.',
        beats: [
          { vi: 'Em về rồi hả.', en: 'You are back.', replies: [
            { t: 'Dạ, {p} mới tới.', p: 'em' }, { t: 'Dạ, {p} mới tới.', p: 'chị' }] },
          { vi: "It's fine, we can speak English.", en: '(She switches, without being asked.)', replies: [
            { t: '{p} nói tiếng Việt được mà.', p: 'em' }, { t: 'Thanks.', p: null }] },
          { vi: 'Ngoại hỏi em hoài à. Tuần nào cũng hỏi.', en: 'Grandma asks about you constantly. Every single week.', replies: [
            { t: '{p} biết.', p: 'em' }, { t: '{p} có gọi mà…', p: 'em' }] },
          { vi: 'Em xuống bếp phụ má em đi.', en: 'Go and help your mum in the kitchen.', replies: [
            { t: 'Dạ.', p: null }, { t: 'Chút nữa {p} xuống.', p: 'em' }] } ] },

      na: { name: 'Bé Na', rel: 'Cousin · six years old', room: 'Sân',
        stay: 'She shows you a game with two stones and a bottle cap. The rules change every time you are about to win. You lose for a long time.',
        beats: [
          { vi: 'Lì xì! Lì xì cho con đi!', en: 'Lucky money! Give me lucky money!', replies: [
            { t: '{p} chưa có tiền lẻ.', p: 'chị' }, { t: '{p} chưa có tiền lẻ.', p: 'cháu' }] },
          { vi: 'Chị ở đâu tới vậy?', en: 'Where did you come from?', replies: [
            { t: '{p} ở xa lắm.', p: 'chị' }, { t: '{p} ở Singapore.', p: 'tôi' }] },
          { vi: 'Xa là xa bao nhiêu ạ?', en: 'How far is far?', replies: [
            { t: '{p} bay sáu tiếng.', p: 'chị' }, { t: 'Xa lắm.', p: null }] } ] }
    },
    after: [
      ['Linh', 'Má để con rửa cho.'], ['Má', 'Thôi. Mai con còn đi làm.'], ['Linh', 'Con hông mệt.'],
      ['Dì Ba', 'Còn mấy đòn bánh này gói lại cho thằng Tú mai nó qua.'],
      ['Má', 'Gói đôi đòn thôi. Nó có ăn đâu.'], ['Dì Ba', 'Nó ăn đó chớ. Năm ngoái nó ăn hết cả dĩa.'],
      ['Linh', 'Năm ngoái là con ăn.'], ['Dì Ba', '(cười)'], ['Má', 'Cái con nhỏ này.'],
      ['Ông ngoại', 'Mấy giờ rồi?'], ['Linh', 'Gần sáu giờ rồi ngoại.'], ['Ông ngoại', 'Ừ.'],
      ['Má', 'Ngoại đi nằm đi. Để đó con dọn.'],
      ['Dì Ba', 'Nó đi rồi hả?'], ['Má', 'Đi từ sớm. Mai nó vô học rồi.'], ['Dì Ba', '…'],
      ['Má', 'Mai gọi điện thì biểu nó ăn uống cẩn thận.'], ['Linh', 'Dạ.']
    ]
  }
};


// ---- the refrain. In this house nobody says "I love you". Everybody asks if you have eaten.
// Mẹ already does, in her first beat. Everyone else gets theirs here, in their own register:
// Bà wants to reheat something, Ông manages two syllables, Bông has been told to ask.
const ATE = {
  bac: {
    ba:   { at: 2, vi: 'Ăn cơm chưa cháu? Để bà bảo mẹ cháu hâm lại.', r: ['Dạ, {p} ăn rồi ạ.', '{p} chưa ăn ạ.'] },
    ong:  { at: 2, replace: true, vi: 'Ăn chưa?', r: ['Dạ, {p} ăn rồi ông.', '(lấy một miếng bánh)'] },
    di:   { at: 2, vi: 'Ăn cơm chưa cháu? Để cô gói cho cháu mang về.', r: ['{p} ăn rồi ạ.', '{p} chưa ạ.'] },
    cau:  { at: 0, vi: 'Ăn gì chưa? Ngồi xuống uống với chú một ly.', r: ['Dạ, {p} ăn rồi chú.', '(ngồi xuống)'] },
    linh: { at: 2, vi: 'Ăn gì chưa? Chị nấu mì cho.', r: ['{p} ăn rồi.', 'Chưa. Chị nấu đi.'] },
    na:   { at: 1, vi: 'Mẹ em bảo phải hỏi chị ăn cơm chưa.', r: ['{p} ăn rồi.', 'Rồi. Còn em ăn chưa?'] } },
  trung: {
    ba:   { at: 2, vi: 'Ăn cơm chưa cháu? Để mệ biểu mạ cháu hâm lại.', r: ['Dạ, {p} ăn rồi mệ.', '{p} chưa ăn mệ.'] },
    ong:  { at: 2, replace: true, vi: 'Ăn chưa?', r: ['Dạ, {p} ăn rồi ông.', '(lấy một miếng bánh)'] },
    di:   { at: 2, vi: 'Ăn cơm chưa cháu? Để o gói cho cháu mang về.', r: ['{p} ăn rồi o.', '{p} chưa o.'] },
    cau:  { at: 0, vi: 'Ăn chi chưa? Ngồi xuống uống với cậu một ly.', r: ['Dạ, {p} ăn rồi cậu.', '(ngồi xuống)'] },
    linh: { at: 2, vi: 'Ăn chi chưa? Chị nấu mì cho.', r: ['{p} ăn rồi.', 'Chưa. Chị nấu đi.'] },
    na:   { at: 1, vi: 'Mạ em biểu phải hỏi chị ăn cơm chưa.', r: ['{p} ăn rồi.', 'Rồi. Còn em ăn chưa?'] } },
  nam: {
    ba:   { at: 2, vi: 'Ăn cơm chưa con? Để ngoại biểu má con hâm lại.', r: ['Dạ, {p} ăn rồi ngoại.', '{p} chưa ăn ngoại.'] },
    ong:  { at: 2, replace: true, vi: 'Ăn chưa?', r: ['Dạ, {p} ăn rồi ngoại.', '(lấy một miếng bánh)'] },
    di:   { at: 2, vi: 'Ăn cơm chưa con? Để dì gói cho con mang về.', r: ['{p} ăn rồi dì.', '{p} chưa dì.'] },
    cau:  { at: 0, vi: 'Ăn gì chưa? Ngồi xuống uống với cậu ly nè.', r: ['Dạ, {p} ăn rồi cậu.', '(ngồi xuống)'] },
    linh: { at: 2, vi: 'Ăn gì chưa? Chị nấu mì cho.', r: ['{p} ăn rồi.', 'Chưa. Chị nấu đi.'] },
    na:   { at: 1, vi: 'Má em biểu phải hỏi chị ăn cơm chưa.', r: ['{p} ăn rồi.', 'Rồi. Còn em ăn chưa?'] } }
};
const ATE_EN = {
  ba:   ["Have you eaten? I'll tell your mother to heat something up.", ["Yes, I've eaten, Grandma.", 'Not yet.']],
  ong:  ['Eaten yet? (He moves the plate of cake an inch towards you.)', ["Yes, I've eaten, Grandpa.", '(take a piece)']],
  di:   ["Have you eaten? I'll wrap some for you to take back.", ["Yes, I've eaten.", 'Not yet.']],
  cau:  ['Eaten anything? Sit and have a drink with me.', ["Yes, I've eaten, Uncle.", '(sit down)']],
  linh: ["Have you eaten? I'll make you noodles.", ["I've eaten.", "Not yet \u2014 go on, then."]],
  na:   ["Mum told me I have to ask if you've eaten yet.", ["I've eaten.", 'Yes. Have you?']]
};
for (const [k, d] of Object.entries(DIALECTS)) {
  d.cast.me.beats[0].ask = true;
  for (const [who, a] of Object.entries(ATE[k])) {
    const c = d.cast[who], P = SELF[k][who];
    const beat = { vi: a.vi, en: ATE_EN[who][0], ask: true,
      replies: a.r.map(t => (/\{p\}/.test(t) ? { t, p: P } : { t, p: null })) };
    c.beats.splice(a.at, a.replace ? 1 : 0, beat);
  }
}
for (const [who, a] of Object.entries(ATE_EN)) {
  const at = { ba: 2, ong: 2, di: 2, cau: 0, linh: 2, na: 1 }[who];
  REPLY_EN[who].splice(at, who === 'ong' ? 1 : 0, a[1]);
}

// The altar takes the same word you use for a parent.
for (const [k, d] of Object.entries(DIALECTS)) {
  d.cast.altar = { name: 'Bàn thờ', rel: 'The ancestors', room: 'Phòng khách', isAltar: true,
    stay: 'You stay until the stick has burned down. Nobody comes to tell you how long is long enough.',
    beats: ALTAR_BEATS };
  d.self = SELF[k];
}
const ORDER = ['me', 'linh', 'ba', 'ong', 'di', 'cau', 'na', 'altar'];
// who is speaking after you have gone
const AFTER_WHO = { 'Linh': 'Cousin', 'Mẹ': 'Mother', 'Mạ': 'Mother', 'Má': 'Mother',
  'Cô Lan': 'Aunt', 'O Hoa': 'Aunt', 'Dì Ba': 'Aunt', 'Ông': 'Grandfather', 'Ông ngoại': 'Grandfather' };

// Things you cannot do in this house. Offered, then gently refused.
const REFUSALS = {
  bac: [
    ['the tray of glasses', 'Ngồi đi, ngồi đi. Để cô.', 'Sit down, sit down. Leave it to me.'],
    ['the washing up', 'Thôi, để đấy. Khách khứa gì mà rửa bát.', 'Leave it. Guests do not wash up.'],
    ['the pot on the stove', 'Nóng đấy! Ra ngoài kia ngồi.', 'That is hot. Go and sit outside.'],
    ['the broom', 'Mùng một không quét. Cháu để đấy.', 'You do not sweep on the first day. Put it down.']
  ],
  trung: [
    ['the tray of glasses', 'Ngồi đi, ngồi đi. Để o.', 'Sit down, sit down. Leave it to me.'],
    ['the washing up', 'Thôi, để đó. Khách khứa chi mà rửa chén.', 'Leave it. Guests do not wash up.'],
    ['the pot on the stove', 'Nóng đó! Ra ngoài tê ngồi.', 'That is hot. Go and sit outside.'],
    ['the broom', 'Mùng một không quét mô. Cháu để đó.', 'You do not sweep on the first day. Put it down.']
  ],
  nam: [
    ['the tray of glasses', 'Ngồi đi, ngồi đi. Để dì.', 'Sit down, sit down. Leave it to me.'],
    ['the washing up', 'Thôi, để đó. Khách khứa gì mà rửa chén.', 'Leave it. Guests do not wash up.'],
    ['the pot on the stove', 'Nóng đó! Ra ngoài kia ngồi.', 'That is hot. Go and sit outside.'],
    ['the broom', 'Mùng một hông có quét. Con để đó.', 'You do not sweep on the first day. Put it down.']
  ]
};
