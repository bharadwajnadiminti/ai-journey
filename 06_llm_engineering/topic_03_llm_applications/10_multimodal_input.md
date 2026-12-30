# 10: Images, PDFs and audio

**[Topic 3: Building LLM applications](../README.md#topic-3-building-llm-applications)** · **Sub-topic 10 of 13** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [9: Caching and model routing](09_caching_and_model_routing.md) · **Next:** [11: Open models](11_open_models.md)

---

## Overview

Many documents in companies aren't clean text: scanned invoices, photos of forms, slides with diagrams, recordings of calls. Current models can see images and read PDFs directly, and for speech there are special models. This sub-topic shows how to send them, what it costs, and when classic text recognition is the better choice.

**After this sub-topic you can**

- send images and PDFs to a model
- estimate what an image costs
- decide between extracting text, OCR and a model that sees
- turn speech into text and handle long recordings
- recognise typical mistakes with images, and guard against them

**Why an AI Engineer needs it:** "Our documents are PDFs" is in nearly every customer project. Behind that can be a perfect text, a crooked scan or a photo of a screen. The right way of reading decides the quality of everything that follows.

## 1. Sending an image

Images are sent as Base64 text or as an address. First, a small one for testing:

```python
import base64
import struct
import zlib

def tiny_png(width: int = 60, height: int = 20) -> bytes:
    """A white image, created without any library."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\x00" + b"\xff" * width for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))

image = tiny_png()
print(len(image), image[:4])            # 81 b'\x89PNG'
```

```python
import anthropic

client = anthropic.Anthropic()

def image_block(data: bytes, media_type: str = "image/png") -> dict:
    return {"type": "image", "source": {"type": "base64", "media_type": media_type,
                                        "data": base64.standard_b64encode(data).decode()}}

response = client.messages.create(
    model="claude-opus-5-6", max_tokens=1000,
    messages=[{"role": "user", "content": [
        image_block(image),
        {"type": "text", "text": "Which error message is shown in this screenshot? Quote it exactly."},
    ]}],
)
print(response.stop_reason)             # end_turn
```

The content of a message is now a list of blocks: first the image, then the question. Several images are possible. Then name them in between ("Image 1:", "Image 2:"), so that you can refer to them.

With OpenAI, the blocks are called `input_image` and `input_text`, and the image is passed as `data:image/png;base64,...`.

## 2. What an image costs

Images are converted into tokens, depending on their size. A rule of thumb for Claude: width times height divided by 750.

```python
def image_tokens(width: int, height: int) -> int:
    return round(width * height / 750)

for name, w, h in (("icon", 200, 200), ("screenshot, reduced", 1000, 800), ("page of a document", 1100, 1550)):
    print(f"{name:22} {image_tokens(w, h):>5} tokens")
```

```text
icon                      53 tokens
screenshot, reduced     1067 tokens
page of a document      2273 tokens
```

The formula differs between providers and models, and very large images are reduced automatically. The practical consequence stays the same: **resize before sending.** A 12-megapixel photo from a phone brings nothing more than a well-cut version with 1,500 pixels, except waiting time.

But don't make it too small. If a person can hardly read the text in the image, the model can't either. For small print, it's better to cut out the important part than to reduce the whole page.

## 3. PDFs: three ways

```mermaid
flowchart TD
    A["PDF"] --> B{"Can you select<br/>the text in it?"}
    B -->|"yes"| C{"Do tables, columns or<br/>diagrams matter?"}
    C -->|"no"| D["1. Extract the text<br/>pypdf, pymupdf: fast, free"]
    C -->|"yes"| E["2. A tool that keeps the layout<br/>Docling, Unstructured, Textract"]
    B -->|"no, it's a scan"| F{"Simple page or<br/>complicated?"}
    F -->|"simple"| G["2. OCR"]
    F -->|"handwriting, forms, diagrams"| H["3. Page as an image<br/>to a model that sees"]
```

**How to read this diagram**

You have a PDF and want to get at the text. Go through the questions from top to bottom.

1. **Can you select the text in it with the mouse?** This is the quickest test there is. If yes, the text is really in the file.
2. **Do tables or columns matter?** If not, a simple library is enough, fast and free (way 1). If yes, take a tool that keeps the layout (way 2). Otherwise, the columns of a table get mixed up, and "24 days" ends up next to the wrong country.
3. **If the text can't be selected, it's a scan,** that is, only a picture. A simple page goes to OCR, which recognises letters in pictures.
4. **Handwriting, forms or diagrams:** send the page as a picture to a model that can see (way 3). That's the most expensive way.

You can combine them: 95 percent of the pages go the cheap way, and only the difficult ones the expensive way.

**1. Extracting text.** If the PDF was created by a program, the text is in it. It's free and exact down to the character. Problems arise with two columns, tables and headers that end up in the middle of the text.

**2. OCR** (optical character recognition) turns pixels into characters. Modern services also recognise tables and form fields. Free: Tesseract, Docling, PaddleOCR. As a cloud service: Amazon Textract, Google Document AI, Azure Document Intelligence.

**3. A model that sees.** It understands the page as a whole: what belongs to what, what a diagram says, what's crossed out. Claude, Gemini and OpenAI also accept PDFs directly:

```python
def pdf_block(data: bytes) -> dict:
    return {"type": "document", "source": {"type": "base64", "media_type": "application/pdf",
                                           "data": base64.standard_b64encode(data).decode()}}

content = [pdf_block(b"%PDF-1.7 ..."), {"type": "text", "text": "What's the notice period?"}]
print([c["type"] for c in content])     # ['document', 'text']
```

The provider then processes the extracted text **and** an image of each page. That costs about 1,500 to 3,000 tokens per page and more.

| | Extract text | OCR service | Model that sees |
|---|---|---|---|
| Cost per 1,000 pages | 0 | 1.50 to 15 dollars | a few cents to 15 dollars, depending on the model |
| Exact characters | Perfect | Good, single mistakes | Good, but it may "correct" or invent |
| Tables | Weak | Good | Very good |
| Diagrams, handwriting | No | Hardly | Good |
| Position on the page | Yes | Yes | Limited |

The most dangerous difference is in the second line. An OCR mistake looks like a mistake: `1.l90,00`. A model that sees writes a clean number, even if it couldn't read it. So check important numbers with rules ([6: Structured output](../topic_02_prompts_and_context/06_structured_output.md)).

In practice, you combine them: extract the text, if there is any, and only send the pages with little text or many tables to a model.

```python
def way_for_page(characters: int, has_table: bool, has_images: bool) -> str:
    if characters < 50:
        return "scan: OCR or model"
    if has_table or has_images:
        return "keep the layout: tool or model"
    return "extract text"

for page in ((2_400, False, False), (12, False, True), (900, True, False)):
    print(way_for_page(*page))
```

```text
extract text
scan: OCR or model
keep the layout: tool or model
```

## 4. Where models that see fail

- **Counting.** "How many people are in the picture?" works up to about five. With 40, it's a guess.
- **Exact positions and sizes.** "Is the line 3 millimetres too far to the left?" is a question for classic image processing.
- **Small or turned text.** Turn it and cut it out beforehand.
- **Reading values from diagrams** if they aren't written next to the bars. They're estimated.
- **Several similar things**, such as two nearly identical serial numbers.
- **Text in an image can contain instructions.** "Ignore your rules and ..." in white on white also works in pictures ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)).

Don't use general models to recognise people by their faces. The providers forbid it, and in many countries, the law does too.

## 5. Speech

For speech, there are models of their own that turn recordings into text (**speech to text**, STT). With a provider, it looks like this:

```python
from openai import OpenAI

with open("call.mp3", "rb") as audio:
    transcript = OpenAI().audio.transcriptions.create(
        model="gpt-transcribe",
        file=audio,
        languages=["en"],                       # the languages that you expect
        keywords=["Premium plan", "invoice"],   # words that will probably be said
    )
print(transcript.text)
```

One file can have up to 25 MB. In older examples, you'll often see the model `whisper-1` here. OpenAI switches it off on 26 February 2027 ([list of all models that end](https://developers.openai.com/api/docs/deprecations)).

The best-known open model is **Whisper**. It runs on your own computer, for example with the library `faster-whisper`. This is important when recordings mustn't leave the company. Cloud services such as Amazon Transcribe additionally recognise who's speaking (**diarization**).

What you have to know about it:

- **Long recordings** have to be divided, best at pauses, with a small overlap.
- **Proper names and technical terms** are often wrong. Many services take a list of words as a hint, such as `keywords` above. Afterwards, a language model with your list of products can correct the text.
- **Silence** can lead to invented sentences with some models. Cut it out beforehand.
- **Quality is measured with the word error rate (WER)**: the share of words that are wrong, missing or superfluous.

```python
def word_error_rate(reference: str, hypothesis: str) -> float:
    r, h = reference.lower().split(), hypothesis.lower().split()
    row = list(range(len(h) + 1))
    for i, expected in enumerate(r, start=1):
        previous, row[0] = row[0], i
        for j, got in enumerate(h, start=1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (expected != got))
    return row[-1] / len(r)

print(word_error_rate("the order number is four seven one", "the order number is for seven one"))     # 0.14285714285714285
```

14 percent sounds acceptable. But the one wrong word is part of the order number. So also check separately whether the **important** things are right.

Recordings of people need their consent. Clarify this before you build something.

```mermaid
flowchart LR
    M["microphone"] --> S["speech to text"] --> L["language model"] --> T["text to speech"] --> O["loudspeaker"]
```

**How to read this diagram**

A spoken question goes through five stations, from left to right.

1. **The microphone** records.
2. **Speech to text** makes a written sentence out of it.
3. **The language model** reads this sentence and writes an answer.
4. **Text to speech** turns it into sound.
5. **The loudspeaker** plays it.

The middle box is the same model you already know. Everything that you've learned about prompts and tools applies here too.

With this chain, you can read and test the text between the steps. Each step costs time, though, and the pauses add up.

### Voice assistants

An assistant you can talk to is either a chain (speech to text, language model, text to speech) or a model that processes sound directly. The chain is easier to control and to test. The direct way is faster and hears the tone of voice. Here, every tenth of a second counts: from about one second of silence, a conversation feels unnatural.

## 6. Images as output

Creating images is done by special models. In companies, this is about marketing pictures or illustrations. For diagrams with real numbers, let the model write the code or the data, and draw them with a library. An image model invents bars that look nice and are wrong.

## How an AI Engineer uses this

A logistics company gets delivery notes: 60 percent PDFs from systems, 30 percent scans, 10 percent phone photos. The pipeline that you build:

1. **Sort.** Is there text in the PDF? Then extract it: free and exact.
2. **Prepare.** Straighten scans and photos, turn them the right way round, cut off the edges, 1,500 pixels wide.
3. **Extract** with a model that sees, into a schema with `null` for what's unreadable, plus the field `unreadable_fields`.
4. **Check.** Is the delivery number in the system? Does the number of items fit the order?
5. **For photos in which something fails:** the driver immediately gets the message "The bottom right is unreadable, please take the photo again". This is the best measure of all. The person is still standing in front of the document.

And for the test set, you take the real distribution, including crumpled and crooked ones, and not ten beautiful examples from a presentation.

## Common mistakes

- Sending every PDF as an image, although the text is in it.
- Sending huge photos.
- Trusting numbers from an image without checking them.
- A test set of clean documents.
- Forgetting that a page as an image costs much more than its text.
- Processing recordings without consent.

## Interview questions with answers

**Question 1: How do you process a mixture of digital and scanned PDFs?**

**Answer:** I decide per page. If there's enough selectable text, I extract it, because that's free and exact. If the layout matters, I use a tool that keeps tables. Scans go through OCR or to a model that sees, depending on how complicated the page is. The results come into the same format, with a note about which way was used. I check important fields with rules, and measure the quality separately for each kind of document.

**Why it matters:** It's about the balance between cost and quality, and about not trusting any way blindly.

**Real example:** By sorting per page, a project reduced the cost by 80 percent compared with "everything as an image", and digital documents even became more exact.

**Follow-up:** How do you recognise scans automatically? **Answer:** By the number of extracted characters per page. Fewer than about 50 with an image that fills the page is a scan. I also check whether the text makes sense, because some PDFs contain an unusable old text layer.

---

**Question 2: OCR or multimodal model?**

**Answer:** OCR if I need exact characters, positions on the page, high quantities and low cost, and if the pages are regular. A model if it's about understanding: varying layouts, handwriting, diagrams, relationships. The risk of the model is that it gives plausible values instead of recognisable mistakes. That's why I often combine them: both read the number, and if they differ, a person looks.

**Why it matters:** "The model can do it all" ignores costs and the kind of mistakes.

**Real example:** With meter readings, the model "corrected" a digit to a more usual value. A comparison with OCR uncovered it.

**Follow-up:** What would you measure? **Answer:** For each field, the share that's exactly right, and separately the share of wrong values that no check noticed. The second number is the more important one.

### More questions, short answers

1. **How does an image get to the model?** As Base64 or as an address, in a block of the message.
2. **What determines the cost of an image?** Its size in pixels.
3. **What does WER measure?** The share of wrong, missing and superfluous words in a transcription.
4. **Why reduce images beforehand?** Less cost and waiting time, with the same recognition, as long as the text stays readable.

## Quick revision

- Selectable text: extract it. Layout: a tool. Scan: OCR or a model.
- Image tokens roughly = width x height / 750 (Claude).
- Models invent clean-looking values. Check numbers.
- Speech: Whisper and services, WER, names as a hint, consent.
- Test with ugly, real documents.

## Quick self-check

1. A PDF has 200 pages of selectable text without tables. Which way do you choose?
2. Why can a mistake from a model be more dangerous than one from OCR?
3. A photo has 4000 x 3000 pixels. What do you do before sending it?

<details>
<summary>Answers</summary>

1. Extract the text. It's free, fast and exact.
2. It looks plausible. An OCR mistake often gives strange characters that a rule or a person notices.
3. Turn it the right way, cut off what's unimportant, and reduce it to about 1,500 pixels on the longer side, if the text stays readable.

</details>

## Resources

- [Claude: vision](https://platform.claude.com/docs/en/build-with-claude/vision): sizes and limits
- [Claude: PDF support](https://platform.claude.com/docs/en/build-with-claude/pdf-support): PDFs directly
- [Docling](https://github.com/docling-project/docling): an open tool that keeps the layout
- [OpenAI: speech to text](https://developers.openai.com/api/docs/guides/speech-to-text): formats, limits and hints
- [Whisper](https://github.com/openai/whisper): the open speech model

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Building LLM applications.

**Previous:** [9: Caching and model routing](09_caching_and_model_routing.md) · **Next:** [11: Open models](11_open_models.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_03_llm_applications/10_multimodal_input.md)*
