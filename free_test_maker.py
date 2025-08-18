import streamlit as st
from io import BytesIO
from docx import Document
from openpyxl import Workbook
import random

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
topic = st.sidebar.text_input("Сэдэв")

# ---------------- Жишээ асуултууд ----------------
mongol_questions = {
    "Математик": [
        {"text": "Тэгшитгэл 2x + 5 = 15-ын шийд хэд вэ?",
         "options": ["A. 5", "B. 10", "C. 7.5", "D. 12"], "answer": "A. 5"}
    ]
}

def get_mongol_questions(subject):
    return mongol_questions.get(subject, [])

# ---------------- Текстээс Multichoice асуулт үүсгэх ----------------
def generate_mcq_from_text(text):
    sentences = [s.strip() for s in text.split('.') if len(s.split()) > 5]
    questions = []

    for s in sentences[:3]:
        correct = s
        # Санамсаргүй буруу сонголтууд
        fake_answers = [
            s.replace("нь", "биш"), 
            "Эсрэг утгатай тайлбар",
            "Холбогдолгүй өгүүлбэр"
        ]
        options = [correct] + random.sample(fake_answers, 3)
        random.shuffle(options)

        question = {
            "type": "Олон сонголт",
            "text": f"{s} гэсэн өгүүлбэрийн зөв тайлбар аль нь вэ?",
            "options": [f"{chr(65+i)}. {opt}" for i, opt in enumerate(options)],
            "answer": next(f"{chr(65+i)}. {opt}" for i, opt in enumerate(options) if opt == correct),
            "points": 1
        }
        questions.append(question)
    return questions

# ---------------- Экспорт TXT ----------------
def export_txt():
    content = f"{subject} хичээлийн тест\nАнги: {grade}\nСэдэв: {topic}\nНийт оноо: {sum(q['points'] for q in st.session_state.questions)}\n\n"
    for i, q in enumerate(st.session_state.questions, 1):
        content += f"{i}. {q['text']} ({q['points']} оноо)\n"
        if q['type'] == "Олон сонголт":
            for opt in q['options']:
                content += f"   {opt}\n"
        content += "\n"
    content += "\nХариултууд:\n"
    for i, q in enumerate(st.session_state.questions, 1):
        content += f"{i}. {q['answer']}\n"
    return content.encode("utf-8")

# ---------------- Экспорт DOCX ----------------
def export_docx():
    doc = Document()
    doc.add_heading(f"{subject} хичээлийн тест", level=1)
    doc.add_paragraph(f"Анги: {grade}")
    doc.add_paragraph(f"Сэдэв: {topic}\n")

    for i, q in enumerate(st.session_state.questions, 1):
        doc.add_paragraph(f"{i}. {q['text']} ({q['points']} оноо)")
        if q['type'] == "Олон сонголт":
            for opt in q['options']:
                doc.add_paragraph(opt, style="List Bullet")
        doc.add_paragraph("")

    doc.add_heading("Хариултууд", level=2)
    for i, q in enumerate(st.session_state.questions, 1):
        doc.add_paragraph(f"{i}. {q['answer']}")

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer

# ---------------- Экспорт Excel (Google Form) ----------------
def export_excel():
    wb = Workbook()
    ws = wb.active
    ws.append(["Question", "Option 1", "Option 2", "Option 3", "Option 4", "Correct Answer"])

    for q in st.session_state.questions:
        if q['type'] == "Олон сонголт":
            row = [q['text']]
            opts = q['options'][:4] if q['options'] else ["", "", "", ""]
            while len(opts) < 4:
                opts.append("")
            row.extend(opts)
            row.append(q['answer'])
            ws.append(row)
        else:
            ws.append([q['text'], "", "", "", "", q['answer']])

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer

# ---------------- Үндсэн хэсэг ----------------
st.header("1. Жишээ асуулт авах")
if st.button("Жишээ асуулт нэмэх"):
    example_questions = get_mongol_questions(subject)
    for q in example_questions:
        q["type"] = "Олон сонголт"
        q["points"] = 1
        st.session_state.questions.append(q)
    st.success(f"{len(example_questions)} асуулт нэмэгдлээ!")

st.header("2. Гараар асуулт нэмэх")
qtype = st.selectbox("Асуултын төрөл", ["Олон сонголт", "Үнэн/Худал", "Богино хариулт"])
qtext = st.text_area("Асуултын текст")
if qtype == "Олон сонголт":
    options = st.text_area("Сонголтууд", "A. Сонголт 1\nB. Сонголт 2\nC. Сонголт 3\nD. Сонголт 4").splitlines()
    answer = st.selectbox("Зөв хариулт", options)
elif qtype == "Үнэн/Худал":
    options, answer = None, st.radio("Зөв хариулт", ["Үнэн", "Худал"])
else:
    options, answer = None, st.text_input("Зөв хариулт")
points = st.number_input("Оноо", min_value=1, value=1)

if st.button("Асуулт нэмэх"):
    st.session_state.questions.append({
        "type": qtype, "text": qtext, "options": options, "answer": answer, "points": points
    })
    st.success("Асуулт нэмэгдлээ!")

st.header("3. Текстээс олон сонголттой асуулт үүсгэх")
text_input = st.text_area("Текст оруулах")
if st.button("Асуулт үүсгэх") and text_input.strip():
    new_qs = generate_mcq_from_text(text_input)
    st.session_state.questions.extend(new_qs)
    st.success(f"{len(new_qs)} асуулт үүсгэлээ!")

st.header("4. Бэлэн асуултууд")
for i, q in enumerate(st.session_state.questions, 1):
    with st.expander(f"Асуулт #{i}"):
        new_text = st.text_input(f"Асуулт текст #{i}", q['text'])
        q['text'] = new_text
        if q['type'] == "Олон сонголт":
            new_opts = st.text_area(f"Сонголтууд #{i}", "\n".join(q['options'])).splitlines()
            q['options'] = new_opts
            q['answer'] = st.selectbox(f"Зөв хариулт #{i}", new_opts, index=new_opts.index(q['answer']) if q['answer'] in new_opts else 0)
        else:
            q['answer'] = st.text_input(f"Зөв хариулт #{i}", q['answer'])
        if st.button(f"Асуулт устгах #{i}"):
            st.session_state.questions.pop(i-1)
            st.experimental_rerun()

st.header("5. Тест экспортлох")
if st.session_state.questions:
    st.download_button("TXT татах", export_txt(), file_name="test.txt", mime="text/plain")
    st.download_button("Word татах", export_docx(), file_name="test.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    st.download_button("Excel (Google Form) татах", export_excel(), file_name="test.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
