import streamlit as st
import requests
import html
from io import StringIO

# Вэб хуудасны тохиргоо
st.set_page_config(page_title="Багшийн Тест Бэлтгэгч", layout="centered")
st.title("📝 Багшийн Тест Бэлтгэгч")

# Асуултуудыг хадгалах
if 'questions' not in st.session_state:
    st.session_state.questions = []

# 1. Анги, хичээл сонгох
st.sidebar.header("Үндсэн тохиргоо")
grade = st.sidebar.selectbox("Анги", ["7", "8", "9", "10", "11", "12"])
subject = st.sidebar.selectbox("Хичээл", [
    "Математик", "Физик", "Хими", "Биологи", 
    "Монгол хэл", "Англи хэл", "Түүх", "Газарзүй"
])

# 2. Сэдэв оруулах
topic = st.sidebar.text_input("Сэдэв (жишээ нь: Ньютоны хууль, Фотосинтез)")

# 3. Монгол хэл дээрх жишээ асуултууд
mongol_questions = {
     "Математик": [
        {
            "text": "Тэгшитгэл 2x + 5 = 15-ын шийд хэд вэ?",
            "options": ["A. 5", "B. 10", "C. 7.5", "D. 12"],
            "answer": "A. 5"
        },
        {
            "text": "Гурвалжны дотоод өнцгүүдийн нийлбэр хэд вэ?",
            "options": ["A. 90°", "B. 180°", "C. 270°", "D. 360°"],
            "answer": "B. 180°"
        },
        {
            "text": "Тэгш өнцөгт гурвалжны гипотенуз 10 см, нэг катет 6 см бол нөгөө катет хэд вэ?",
            "options": ["A. 4 см", "B. 6 см", "C. 8 см", "D. 12 см"],
            "answer": "C. 8 см"
        },
        {
            "text": "x² - 5x + 6 = 0 тэгшитгэлийн шийд хэд вэ?",
            "options": ["A. 2 ба 3", "B. -2 ба -3", "C. 1 ба 6", "D. -1 ба -6"],
            "answer": "A. 2 ба 3"
        },
        {
            "text": "12-ын анхны хуваагч хэдэн ширхэг вэ?",
            "options": ["A. 2", "B. 3", "C. 4", "D. 5"],
            "answer": "B. 3"
        }
    ],
    "Физик": [
        {
            "text": "Ньютоны хэд дэх хууль нь F=ma томъёогоор илэрхийлэгдэх вэ?",
            "options": ["A. 1-р хууль", "B. 2-р хууль", "C. 3-р хууль", "D. 4-р хууль"],
            "answer": "B. 2-р хууль"
        },
        {
            "text": "Дараах хэмжигдэхүүнүүдийн аль нь скаляр хэмжигдэхүүн биш вэ?",
            "options": ["A. Температур", "B. Хугацаа", "C. Хурд", "D. Эзлэхүүн"],
            "answer": "C. Хурд"
        },
        {
            "text": "Цахилгаан гүйдлийн нэгж юу вэ?",
            "options": ["A. Вольт", "B. Ампер", "C. Ом", "D. Ватт"],
            "answer": "B. Ампер"
        },
        {
            "text": "Дулааны энергийг дамжуулах ямар арга байхгүй вэ?",
            "options": ["A. Дамжуулалт", "B. Конвекц", "C. Цацраг", "D. Диффузи"],
            "answer": "D. Диффузи"
        },
        {
            "text": "Аль нь энерги хадгалагдах хуульд нийцэхгүй вэ?",
            "options": ["A. Потенциал энерги", "B. Кинетик энерги", "C. Дулааны энерги", "D. Шинэ энерги үүсгэх"],
            "answer": "D. Шинэ энерги үүсгэх"
        }
    ],
    "Монгол хэл": [
        {
            "text": "Дараах үгсийн аль нь зөв бичгдсэн вэ?",
            "options": ["A. багш", "B. багшъ", "C. багшь", "D. багшы"],
            "answer": "A. багш"
        },
        {
            "text": "Аль нь зөв цэгтэй үг вэ?",
            "options": ["A. байна", "B. байна.", "C. байна..", "D. байна..."],
            "answer": "B. байна."
        },
        {
            "text": "Дараах өгүүлбэрийн аль нь зөв вэ?",
            "options": ["A. Би сургууль явна", "B. Би сургууль явав", "C. Би сургууль явах", "D. Би сургууль явдаг"],
            "answer": "A. Би сургууль явна"
        },
        {
            "text": "Аль нь зөв хэрэглээ вэ?",
            "options": ["A. ном уншив", "B. ном уншлаа", "C. ном уншсан", "D. ном уншина"],
            "answer": "B. ном уншлаа"
        },
        {
            "text": "Аль үг нь жинхэнэ нэр үг биш вэ?",
            "options": ["A. хүн", "B. морь", "C. гүйх", "D. байшин"],
            "answer": "C. гүйх"
        }
    ]
}

def get_mongol_questions(subject):
    """Сэдвийн дагуу монгол хэл дээрх жишээ асуултуудыг буцаана"""
    return mongol_questions.get(subject, [])

# 4. Текстээс энгийн асуулт үүсгэх (Монгол хэл)
def generate_questions_from_mongol_text(text):
    """Монгол хэл дээрх текстээс асуулт үүсгэх"""
    sentences = [s.strip() for s in text.split('.') if len(s) > 20]
    questions = []
    
    question_words = ["юу", "хэн", "хэзээ", "хаана", "яагаад", "яаж"]
    
    for i, sentence in enumerate(sentences[:3]):
        if any(word in sentence for word in question_words):
            continue
            
        if len(sentence.split()) > 4:
            question = {
                "type": "Богино хариулт",
                "text": sentence[:-1] + " гэж юу вэ?" if not sentence.endswith("?") else sentence,
                "answer": sentence,
                "points": 1
            }
            questions.append(question)
    
    return questions

# 5. Тестийг экспортлох (Монгол хэл)
def export_test():
    """Тестийг текст форматаар экспортлох"""
    test_content = f"{subject} хичээлийн тест\nАнги: {grade}\nСэдэв: {topic}\nНийт оноо: {sum(q['points'] for q in st.session_state.questions)}\n\n"
    
    for i, q in enumerate(st.session_state.questions, 1):
        test_content += f"{i}. {q['text']} ({q['points']} оноо)\n"
        if q['type'] == "Олон сонголт":
            for opt in q['options']:
                test_content += f"   {opt}\n"
        test_content += "\n"
    
    # Хариултын хуудсыг нэмэх
    test_content += "\n\nХариултууд:\n"
    for i, q in enumerate(st.session_state.questions, 1):
        test_content += f"{i}. {q['answer']}\n"
    
    return test_content

# ==================== ҮНДСЭН ХЭСЭГ ====================

# Жишээ асуулт авах
st.header("1. Жишээ асуулт авах")

if st.button("Монгол хэл дээрх жишээ асуулт авах"):
    example_questions = get_mongol_questions(subject)
    if example_questions:
        for q in example_questions:
            new_question = {
                "type": "Олон сонголт",
                "text": q["text"],
                "options": q["options"],
                "answer": q["answer"],
                "points": 1
            }
            st.session_state.questions.append(new_question)
        st.success(f"{len(example_questions)} жишээ асуулт нэмэгдлээ!")
    else:
        st.warning("Энэ хичээлд зориулсан жишээ асуулт байхгүй байна")

# Гараар асуулт нэмэх
st.header("2. Гараар асуулт нэмэх")

question_type = st.selectbox("Асуултын төрөл", ["Олон сонголт", "Үнэн/Худал", "Богино хариулт"])
question_text = st.text_area("Асуултын текст (монгол хэлээр)")

if question_type == "Олон сонголт":
    options = st.text_area("Сонголтууд (нэг мөрөнд нэг сонголт)", "A. Эхний сонголт\nB. Хоёр дахь сонголт\nC. Гурав дахь сонголт\nD. Дөрөв дэх сонголт")
    correct_option = st.selectbox("Зөв хариулт", options.split('\n'))
elif question_type == "Үнэн/Худал":
    correct_option = st.radio("Зөв хариулт", ["Үнэн", "Худал"])
else:
    correct_option = st.text_input("Зөв хариулт (монгол хэлээр)")

points = st.number_input("Оноо", min_value=1, value=1)

if st.button("Асуулт нэмэх"):
    if question_text.strip() == "":
        st.error("Асуултын текст оруулна уу!")
    else:
        new_question = {
            "type": question_type,
            "text": question_text,
            "options": options.split('\n') if question_type == "Олон сонголт" else None,
            "answer": correct_option,
            "points": points
        }
        st.session_state.questions.append(new_question)
        st.success("Асуулт амжилттай нэмэгдлээ!")

# Текстээс асуулт үүсгэх
st.header("3. Текстээс асуулт үүсгэх")

input_text = st.text_area("Монгол хэл дээрх текст оруулах", height=150, 
                         placeholder="Энд текстээ оруулна уу. Жишээ нь: Ньютоны хоёр дахь хууль нь биетийн хурдатлыг тодорхойлдог.")

if st.button("Текстээс асуулт үүсгэх") and input_text.strip():
    generated_questions = generate_questions_from_mongol_text(input_text)
    if generated_questions:
        st.session_state.questions.extend(generated_questions)
        st.success(f"{len(generated_questions)} асуулт үүслээ!")
    else:
        st.warning("Текстээс асуулт үүсгэх боломжгүй байна. Илүү урт текст оруулна уу.")

# Бэлэн асуултуудыг харуулах, засах
st.header("4. Бэлэн асуултууд")

if not st.session_state.questions:
    st.info("Асуулт байхгүй байна. Дээрх хэсгээс асуулт нэмнэ үү")
else:
    for i, q in enumerate(st.session_state.questions, 1):
        with st.expander(f"Асуулт #{i} ({q['type']} - {q['points']} оноо)", expanded=False):
            st.write(f"**Асуулт**: {q['text']}")
            
            if q['type'] == "Олон сонголт":
                st.write("**Сонголтууд**:")
                for opt in q['options']:
                    st.write(f"- {opt}")
            
            st.write(f"**Зөв хариулт**: {q['answer']}")
            
            # Асуулт засах
            edited_text = st.text_area(f"Асуултын текст засах #{i}", value=q['text'])
            if st.button(f"Асуулт хадгалах #{i}"):
                q['text'] = edited_text
                st.rerun()
            
            if st.button(f"Асуулт устгах #{i}"):
                st.session_state.questions.pop(i-1)
                st.rerun()

# Тестийг экспортлох
st.header("5. Тест экспортлох")

if st.session_state.questions:
    test_content = export_test()
    
    st.download_button(
        label="Текст файл татах (.txt)",
        data=test_content,
        file_name=f"{subject}_test_{grade}_анги.txt",
        mime="text/plain"
    )
    
    st.download_button(
        label="Word файл татах (.docx)",
        data=test_content,
        file_name=f"{subject}_test_{grade}_анги.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    
    st.subheader("Тестийн урьдчилсан харагдац")
    st.text_area("Тестийн агуулга", value=test_content, height=300, disabled=True)
else:
    st.warning("Экспортлох асуулт байхгүй байна")