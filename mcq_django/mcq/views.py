from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .forms import UploadForm, GenerateForm
from .models import UploadedDocument, MCQSet, MCQ
from .extract import extract_text_by_type
from .gemini import generate_mcqs
from fpdf import FPDF


def home(request):
    return render(request, "mcq/upload.html", {"form": UploadForm()})


def upload(request):
    if request.method == "POST":
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save()
            request.session["uploaded_doc_id"] = doc.id
            return redirect("mcq:generate")
        else:
            # Debug: print errors in terminal and show in template
            print(form.errors)
            return render(request, "mcq/upload.html", {"form": form})
    else:
        form = UploadForm()
    return render(request, "mcq/upload.html", {"form": form})


def generate(request):
    doc_id = request.session.get("uploaded_doc_id")
    if not doc_id:
        return redirect("mcq:home")
    doc = UploadedDocument.objects.get(id=doc_id)

    if request.method == "POST":
        form = GenerateForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            n = form.cleaned_data["num_questions"]
            content = extract_text_by_type(doc.file_type, doc.file.path)
            items = generate_mcqs(content, n=n)

            mcq_set = MCQSet.objects.create(title=title, source=doc)
            for item in items:
                MCQ.objects.create(
                    mcq_set=mcq_set,
                    question_text=item["q"],
                    option_a=item["A"],
                    option_b=item["B"],
                    option_c=item["C"],
                    option_d=item["D"],
                    correct_option=item["answer"],
                )
            return redirect("mcq:quiz", pk=mcq_set.id)
    else:
        form = GenerateForm(initial={"title": doc.original_name})

    return render(request, "mcq/generate.html", {"form": form, "doc": doc})


def quiz(request, pk: int):
    mcq_set = get_object_or_404(MCQSet, pk=pk)
    if request.method == "POST":
        score = 0
        total = mcq_set.questions.count()
        for q in mcq_set.questions.all():
            ans = request.POST.get(f"q_{q.id}")
            if ans and ans == q.correct_option:
                score += 1
        request.session["last_score"] = score
        request.session["last_total"] = total
        return redirect("mcq:result", pk=mcq_set.id)

    return render(request, "mcq/quiz.html", {"mcq_set": mcq_set})


def result(request, pk: int):
    mcq_set = get_object_or_404(MCQSet, pk=pk)
    score = request.session.get("last_score")
    total = request.session.get("last_total")
    return render(request, "mcq/result.html", {"mcq_set": mcq_set, "score": score, "total": total})


def download_txt(request, pk: int):
    mcq_set = get_object_or_404(MCQSet, pk=pk)
    lines = []
    for q in mcq_set.questions.all():
        lines.append(q.question_text)
        lines.append(f"A) {q.option_a}")
        lines.append(f"B) {q.option_b}")
        lines.append(f"C) {q.option_c}")
        lines.append(f"D) {q.option_d}")
        lines.append(f"Answer: {q.correct_option}")
        lines.append("")
    content = "\n".join(lines)

    resp = HttpResponse(content, content_type="text/plain")
    resp["Content-Disposition"] = f"attachment; filename=mcq_{pk}.txt"
    return resp


def download_pdf(request, pk: int):
    mcq_set = get_object_or_404(MCQSet, pk=pk)
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, txt=mcq_set.title, ln=True)
    pdf.ln(5)

    for q in mcq_set.questions.all():
        pdf.multi_cell(0, 8, q.question_text)
        pdf.cell(0, 8, txt=f"A) {q.option_a}", ln=True)
        pdf.cell(0, 8, txt=f"B) {q.option_b}", ln=True)
        pdf.cell(0, 8, txt=f"C) {q.option_c}", ln=True)
        pdf.cell(0, 8, txt=f"D) {q.option_d}", ln=True)
        pdf.cell(0, 8, txt=f"Answer: {q.correct_option}", ln=True)
        pdf.ln(4)

    out = pdf.output(dest="S").encode("latin1", errors="ignore")
    resp = HttpResponse(out, content_type="application/pdf")
    resp["Content-Disposition"] = f"attachment; filename=mcq_{pk}.pdf"
    return resp


# def upload_document(request):
#     return HttpResponse("Upload page works!")

