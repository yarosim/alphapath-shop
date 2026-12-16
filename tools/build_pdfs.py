#!/usr/bin/env python3
"""Build the printable citizenship PDFs in products/.

Questions and acceptable answers in the 65/20 pack are transcribed from the
USCIS document "128 Civics Questions and Answers (2025 version)", form M-1778
(09/25), as fetched on December 16, 2026. Officials' names are left blank
because USCIS tells applicants to check uscis.gov/citizenship/testupdates.

Reading and writing word lists follow the USCIS large-print vocabulary lists
(reading rev. 07/14, writing rev. 07/14). Practice sentences are original
combinations of those words. They are not official test sentences.
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem,
    PageBreak, KeepTogether, HRFlowable,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.colors import HexColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "products")
NAVY = HexColor("#1E3A5F")
GOLD = HexColor("#8A5A16")
INK = HexColor("#1A2332")


def styles():
    base = getSampleStyleSheet()
    base.add(ParagraphStyle(name="Cover", fontName="Times-Bold", fontSize=22, leading=26, textColor=NAVY, spaceAfter=8))
    base.add(ParagraphStyle(name="H", fontName="Times-Bold", fontSize=14, leading=18, textColor=NAVY, spaceBefore=12, spaceAfter=4))
    base.add(ParagraphStyle(name="B", fontName="Times-Roman", fontSize=11, leading=15, textColor=INK, spaceAfter=6))
    base.add(ParagraphStyle(name="Small", fontName="Times-Italic", fontSize=9, leading=12, textColor=HexColor("#3F3A34"), spaceAfter=8))
    base.add(ParagraphStyle(name="Q", fontName="Times-Bold", fontSize=12, leading=16, textColor=INK, spaceBefore=8, spaceAfter=3))
    base.add(ParagraphStyle(name="Line", fontName="Times-Roman", fontSize=11, leading=20, textColor=INK, spaceAfter=2))
    return base


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(1.5)
    canvas.line(0.75 * inch, 0.55 * inch, letter[0] - 0.75 * inch, 0.55 * inch)
    canvas.setFont("Times-Italic", 8)
    canvas.setFillColor(HexColor("#3F3A34"))
    canvas.drawString(0.75 * inch, 0.38 * inch, "AlphaPath  ·  Study aid, not legal advice  ·  Not affiliated with USCIS")
    canvas.drawRightString(letter[0] - 0.75 * inch, 0.38 * inch, str(doc.page))
    canvas.restoreState()


def doc_for(path):
    os.makedirs(OUT, exist_ok=True)
    return SimpleDocTemplate(
        path, pagesize=letter,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.7 * inch, bottomMargin=0.75 * inch,
        title=os.path.basename(path), author="AlphaPath",
    )


def bullets(items, st):
    return ListFlowable(
        [ListItem(Paragraph(i, st["B"]), leftIndent=12) for i in items],
        bulletType="bullet", start="•", leftIndent=16,
    )


def build_checklist(st):
    story = []
    story.append(Paragraph("Interview morning checklist", st["Cover"]))
    story.append(Paragraph("A one-page plan for the night before and the morning of a naturalization interview. Free study aid from AlphaPath.", st["B"]))
    story.append(Paragraph("This checklist does not tell you whether you are eligible, what to answer, or which documents your own notice requires. Follow the appointment notice USCIS sent you. USCIS publishes the document list in the Form N-400 instructions and on the study-for-the-test page.", st["Small"]))
    story.append(Paragraph("The night before", st["H"]))
    story.append(bullets([
        "Read the interview notice again. Write down the time, the office address, and what the notice tells you to bring.",
        "Put your Permanent Resident Card (Green Card) and a state-issued photo ID in the same folder, if you have them.",
        "Set aside every passport you have used, including expired ones, so you can match travel stamps to your trip list.",
        "If your name, address, job, or marital status changed after you filed Form N-400, write those changes on a separate sheet. The N-400 interview is also the English speaking test.",
        "Choose the civics list that matches your filing date. USCIS says people who file Form N-400 before October 20, 2025 take the 2008 civics test. People who file on or after October 20, 2025 take the 2025 civics test.",
    ], st))
    story.append(Paragraph("The morning of the interview", st["H"]))
    story.append(bullets([
        "Eat, and leave enough time to arrive early.",
        "Bring the notice, your Green Card, photo ID, and passports.",
        "Bring the folder of changes and trips you filled in. Do not bring original documents you cannot afford to misplace unless the notice asks for them; bring copies if the notice allows it, and follow the notice if it asks for originals.",
        "You may be asked to read one of three sentences out loud and to write one of three sentences. USCIS publishes the reading and writing vocabulary lists. It does not publish a promise that a particular sentence will be used.",
        "On the 2025 civics test, the officer asks up to 20 questions from the list of 128. You pass the civics portion with 12 correct answers. The officer stops when you have 12 correct or 9 incorrect.",
    ], st))
    story.append(Paragraph("Where to check the official rules", st["H"]))
    story.append(bullets([
        "Study for the Test: uscis.gov/citizenship/find-study-materials-and-resources/study-for-the-test",
        "2025 civics test: uscis.gov/citizenship-resource-center/naturalization-test-and-study-resources/2025-civics-test",
        "Answers that name a current official: uscis.gov/citizenship/testupdates",
        "128 questions and answers (2025), USCIS form M-1778 (09/25)",
    ], st))
    story.append(Paragraph("AlphaPath sells printable study tools. We are not USCIS, not a law firm, and not your representative.", st["Small"]))
    path = os.path.join(OUT, "interview-morning-checklist.pdf")
    doc_for(path).build(story, onFirstPage=footer, onLaterPages=footer)


READING = {
    "People": ["Abraham Lincoln", "George Washington"],
    "Civics": ["American flag", "Bill of Rights", "capital", "citizen", "city", "Congress", "country", "Father of Our Country", "government", "President", "right", "Senators", "state/states", "White House"],
    "Places": ["America", "United States", "U.S."],
    "Holidays": ["Presidents' Day", "Memorial Day", "Flag Day", "Independence Day", "Labor Day", "Columbus Day", "Thanksgiving"],
    "Question words": ["How", "What", "When", "Where", "Who", "Why"],
    "Verbs": ["can", "come", "do/does", "elects", "have/has", "is/are/was/be", "lives/lived", "meet", "name", "pay", "vote", "want"],
    "Other (function)": ["a", "for", "here", "in", "of", "on", "the", "to", "we"],
    "Other (content)": ["colors", "dollar bill", "first", "largest", "many", "most", "north", "one", "people", "second", "south"],
}
WRITING = {
    "People": ["Adams", "Lincoln", "Washington"],
    "Civics": ["American Indians", "capital", "citizens", "Civil War", "Congress", "Father of Our Country", "flag", "free", "freedom of speech", "President", "right", "Senators", "state/states", "White House"],
    "Places": ["Alaska", "California", "Canada", "Delaware", "Mexico", "New York City", "United States", "Washington", "Washington, D.C."],
    "Months": ["February", "May", "June", "July", "September", "October", "November"],
    "Holidays": ["Presidents' Day", "Memorial Day", "Flag Day", "Independence Day", "Labor Day", "Columbus Day", "Thanksgiving"],
    "Verbs": ["can", "come", "elect", "have/has", "is/was/be", "lives/lived", "meets", "pay", "vote", "want"],
    "Other (function)": ["and", "during", "for", "here", "in", "of", "on", "the", "to", "we"],
    "Other (content)": ["blue", "dollar bill", "fifty/50", "first", "largest", "most", "north", "one", "one hundred/100", "people", "red", "second", "south", "taxes", "white"],
}
READ_SENTENCES = [
    "Who is George Washington?",
    "Where is the White House?",
    "The President lives in the White House.",
    "What is the capital of the United States?",
    "A citizen can vote.",
    "When is Independence Day?",
    "The American flag has colors.",
    "Senators meet in Congress.",
    "George Washington is the Father of Our Country.",
    "Why do we vote?",
    "Abraham Lincoln was a President.",
    "We have a right.",
]
WRITE_SENTENCES = [
    "Washington is the Father of Our Country.",
    "Lincoln was the President.",
    "The flag is red, white, and blue.",
    "Citizens can vote.",
    "Congress meets here.",
    "The capital is Washington, D.C.",
    "People pay taxes.",
    "We want freedom of speech.",
    "Alaska is one state.",
    "Thanksgiving is in November.",
    "The White House is in Washington, D.C.",
    "Washington, D.C. is the capital.",
]


def word_blocks(groups, st):
    blocks = []
    for name, words in groups.items():
        blocks.append(Paragraph(name, st["H"]))
        blocks.append(Paragraph(", ".join(words), st["B"]))
    return blocks


def build_reading(st):
    story = []
    story.append(Paragraph("Reading and writing drill", st["Cover"]))
    story.append(Paragraph("Practice for the English reading and writing portions of the naturalization test, using the vocabulary USCIS publishes.", st["B"]))
    story.append(Paragraph("How the English test works, from the USCIS page “Study for the Test”", st["H"]))
    story.append(bullets([
        "Speaking: a USCIS officer decides whether you understand English during the eligibility interview on Form N-400.",
        "Reading: you must read out loud 1 of 3 sentences correctly.",
        "Writing: you must write 1 of 3 sentences correctly.",
        "The word lists below follow the USCIS large-print reading list and large-print writing list, both marked rev. 07/14.",
        "The practice sentences were written for this drill. They use those lists. They are not the sentences an officer will use, and USCIS does not publish this drill.",
    ], st))
    story.append(Paragraph("Reading vocabulary", st["Cover"]))
    story.extend(word_blocks(READING, st))
    story.append(Paragraph("Read these sentences out loud", st["H"]))
    story.append(Paragraph("Read one sentence. If you stop, mark it and try again tomorrow. You do not need to be fast.", st["B"]))
    for i, sentence in enumerate(READ_SENTENCES, 1):
        story.append(Paragraph(f"{i}. {sentence}", st["Q"]))
        story.append(Paragraph("I read it clearly:  yes  /  not yet", st["Line"]))
    story.append(PageBreak())
    story.append(Paragraph("Writing vocabulary", st["Cover"]))
    story.extend(word_blocks(WRITING, st))
    story.append(Paragraph("Dictation practice", st["H"]))
    story.append(Paragraph("Ask a helper to read one sentence. Cover this page while you write. Then uncover and compare. Spelling counts, the way it does on the writing test.", st["B"]))
    for i, sentence in enumerate(WRITE_SENTENCES, 1):
        story.append(Paragraph(f"{i}. Write here:", st["Q"]))
        story.append(Paragraph("_" * 48, st["Line"]))
        story.append(Paragraph("_" * 48, st["Line"]))
    story.append(Paragraph("Helper answer key", st["H"]))
    story.append(Paragraph("Read these to the learner. Do not show this list first.", st["Small"]))
    for i, sentence in enumerate(WRITE_SENTENCES, 1):
        story.append(Paragraph(f"{i}. {sentence}", st["B"]))
    story.append(Paragraph("Sources: uscis.gov/sites/default/files/document/guides/reading_vocab_largeprint.pdf and writing_vocab_largeprint.pdf. Test rules: uscis.gov/citizenship/find-study-materials-and-resources/study-for-the-test.", st["Small"]))
    path = os.path.join(OUT, "reading-writing-drill.pdf")
    doc_for(path).build(story, onFirstPage=footer, onLaterPages=footer)
    path = os.path.join(OUT, "reading-writing-drill.pdf")
    return path


# (number, question, answers or None if the applicant must look up a current name)
STARRED = [
    (2, "What is the supreme law of the land?", ["(U.S.) Constitution"]),
    (7, "How many amendments does the U.S. Constitution have?", ["Twenty-seven (27)"]),
    (12, "What is the economic system of the United States?", ["Capitalism", "Free market economy"]),
    (20, "Name one power of the U.S. Congress.", ["Writes laws", "Declares war", "Makes the federal budget"]),
    (30, "What is the name of the Speaker of the House of Representatives now?", None),
    (36, "The President of the United States is elected for how many years?", ["Four (4) years"]),
    (38, "What is the name of the President of the United States now?", None),
    (39, "What is the name of the Vice President of the United States now?", None),
    (44, "Who vetoes bills?", ["The President (of the United States)"]),
    (52, "What is the highest court in the United States?", ["Supreme Court"]),
    (61, "Who is the governor of your state now?", None),
    (66, "What do we show loyalty to when we say the Pledge of Allegiance?", ["The United States", "The flag"]),
    (74, "Who lived in America before the Europeans arrived?", ["American Indians", "Native Americans"]),
    (78, "Who wrote the Declaration of Independence?", ["(Thomas) Jefferson"]),
    (86, "George Washington is famous for many things. Name one.", [
        "“Father of Our Country”",
        "First president of the United States",
        "General of the Continental Army",
        "President of the Constitutional Convention",
    ]),
    (94, "Abraham Lincoln is famous for many things. Name one.", [
        "Freed the slaves (Emancipation Proclamation)",
        "Saved (or preserved) the Union",
        "Led the United States during the Civil War",
        "16th president of the United States",
        "Delivered the Gettysburg Address",
    ]),
    (113, "Martin Luther King, Jr. is famous for many things. Name one.", [
        "Fought for civil rights",
        "Worked for equality for all Americans",
        "Worked to ensure that people would “not be judged by the color of their skin, but by the content of their character”",
    ]),
    (115, "What major event happened on September 11, 2001 in the United States?", [
        "Terrorists attacked the United States",
        "Terrorists took over two planes and crashed them into the World Trade Center in New York City",
        "Terrorists took over a plane and crashed into the Pentagon in Arlington, Virginia",
        "Terrorists took over a plane originally aimed at Washington, D.C., and crashed in a field in Pennsylvania",
    ]),
    (121, "Why does the flag have 13 stripes?", [
        "(Because there were) 13 original colonies",
        "(Because the stripes) represent the original colonies",
    ]),
    (126, "Name three national U.S. holidays.", [
        "New Year’s Day",
        "Martin Luther King, Jr. Day",
        "Presidents Day (Washington’s Birthday)",
        "Memorial Day",
        "Juneteenth",
        "Independence Day",
        "Labor Day",
        "Columbus Day",
        "Veterans Day",
        "Thanksgiving Day",
        "Christmas Day",
    ]),
]


def build_6520(st):
    story = []
    story.append(Paragraph("65/20 civics study pack", st["Cover"]))
    story.append(Paragraph("The 20 starred questions from the 2025 civics test, for applicants who qualify for the 65/20 special consideration.", st["B"]))
    story.append(Paragraph("Who this is for", st["H"]))
    story.append(Paragraph("USCIS says that if you are 65 or older and have been a lawful permanent resident for 20 or more years, you may study the 20 questions marked with an asterisk. The officer asks 10 of those 20. You must answer 6 correctly. You may take the civics test in the language you choose. This rule is on the USCIS “Study for the Test” page and in the introduction to form M-1778 (09/25).", st["B"]))
    story.append(Paragraph("Which test version you take still depends on when you file Form N-400. USCIS says filings before October 20, 2025 use the 2008 civics test. Filings on or after that date use the 2025 test. This pack is the 2025 starred list only. It is not the 2008 list of 20.", st["B"]))
    story.append(Paragraph("How to use the pages", st["H"]))
    story.append(bullets([
        "Cover the answer lines with a card. Say one acceptable answer out loud.",
        "For questions about a current official, write the name you confirmed at uscis.gov/citizenship/testupdates. This pack does not print those names, because they change.",
        "Question 61 depends on where you live. District of Columbia residents should answer that D.C. does not have a governor, which is the note USCIS prints.",
        "The acceptable answers are transcribed from M-1778 (09/25). If USCIS revises the PDF, the revised PDF controls. Re-check it before you rely on a printed copy.",
    ], st))
    story.append(Paragraph("Questions", st["Cover"]))
    for num, question, answers in STARRED:
        block = [Paragraph(f"{num}. {question}", st["Q"])]
        if answers is None:
            block.append(Paragraph("Look up the current answer at uscis.gov/citizenship/testupdates, then write it here:", st["Small"]))
            block.append(Paragraph("Answer: ________________________________", st["Line"]))
        else:
            block.append(Paragraph("One acceptable answer is enough unless the question asks for more.", st["Small"]))
            block.append(Paragraph("Acceptable answers from the USCIS list:", st["B"]))
            block.append(bullets(answers, st))
        story.append(KeepTogether(block))
    story.append(Paragraph("Not affiliated with USCIS. Not legal advice. Not a statement that you qualify for 65/20. Eligibility exceptions are in the USCIS Policy Manual, Volume 12, Part E.", st["Small"]))
    path = os.path.join(OUT, "sixty-five-twenty-study-pack.pdf")
    doc_for(path).build(story, onFirstPage=footer, onLaterPages=footer)


def build_bundle_sheet(st):
    story = []
    story.append(Paragraph("Pathway bundle — what to attach", st["Cover"]))
    story.append(Paragraph("This sheet is the packing list for a single payment link. It is not a substitute for the study files.", st["B"]))
    story.append(Paragraph("When a bundle payment link exists, the buyer should receive all of the following:", st["H"]))
    story.append(bullets([
        "2025 Civics Study Kit — the file already delivered by the existing $12 Stripe payment link (buy.stripe.com/eVqaEXc2w0OMdrYbzC2Jk0U). That file is not stored in this repository.",
        "N-400 Interview Day Binder — the file already delivered by the existing $9 Stripe payment link (buy.stripe.com/3cI28raYs696afMavy2Jk0S). That file is not stored in this repository.",
        "products/reading-writing-drill.pdf — the reading and writing drill built for this rebrand.",
        "products/sixty-five-twenty-study-pack.pdf — the 65/20 pack built for this rebrand.",
    ], st))
    story.append(Paragraph("Do not turn on the bundle button until those four files are the ones the new payment link delivers. Selling the bundle link before that would take payment for files the buyer cannot download.", st["B"]))
    story.append(Paragraph("Proposed bundle price on the site: $29. The four list prices add to $36 ($12 + $9 + $8 + $7). Both the $29 price and the $8 and $7 prices need Simon’s approval. The $12 and $9 prices are the prices already on the live payment links.", st["B"]))
    path = os.path.join(OUT, "pathway-bundle-contents.pdf")
    doc_for(path).build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    st = styles()
    build_checklist(st)
    build_reading(st)
    build_6520(st)
    build_bundle_sheet(st)
    print("wrote PDFs in", OUT)


if __name__ == "__main__":
    main()
