# 13: A chat page with Streamlit

**[Topic 3: Building LLM applications](../README.md#topic-3-building-llm-applications)** · **Sub-topic 13 of 13** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [12: A first LLM application with simple evals](12_first_llm_app_and_evals.md) · **Next:** [What RAG is and when to use it (Retrieval-augmented generation)](../../07_rag/topic_01_retrieval_basics/01_rag_overview.md)

---

## Overview

Your assistant works. But so far, only you can use it, because it runs in your terminal. Next week, five people from another department should try it out. They don't have Python, and they don't want to see any code.

A normal web page would need HTML, CSS, JavaScript and a server. With **Streamlit**, you write the page in Python. Fifteen lines are enough for a chat, and an hour later you can send your colleagues a link.

**After this sub-topic you can**

- build a chat page on which the answer appears word by word
- explain why the whole program runs again with each click, and how the conversation is kept all the same
- collect feedback that you can really use for improvements
- test a page without opening a browser
- protect the page, and put it where others can reach it
- say when Streamlit is no longer enough

**Why an AI Engineer needs it:** nobody can judge an idea by reading your code. With a page, people try it, and you see questions that you'd never have thought of. In companies, many internal AI tools are such pages, and in job interviews with a practical task, a small page often makes the difference.

## 1. The first page

Install Streamlit:

```shell
python -m pip install streamlit anthropic
```

Write this into a file `hello.py`:

```python file=hello.py
import streamlit as st

st.title("How long is this text?")
text = st.text_area("Paste a text here")
if text:
    st.write(f"{len(text.split())} words, about {len(text) // 4} tokens")
```

Start it:

```shell
python -m streamlit run hello.py
```

The browser opens the page at `http://localhost:8501`. When you change the file and save it, the page offers to load the new version. Everything on the page is a function call: `st.title` for a heading, `st.text_area` for an input field, `st.write` for almost any output. The function of an input field returns what the user has typed in.

## 2. The program runs again each time

This is the one idea that you have to understand. Almost all problems of beginners come from it.

```mermaid
flowchart TD
    A["The page is opened"] --> B["The program runs<br/>from the first line to the last"]
    B --> C["The page is finished<br/>and waits"]
    C -->|"click, or a new question"| B
    S[("st.session_state<br/>stays")] <--> B
```

**How to read this diagram**

Look at the arrow that leads back from "waits" to "runs". That's what's unusual here.

1. **Somebody opens the page.** Your program runs once from top to bottom, and each `st.` call puts something on the page.
2. **Then it's finished.** It doesn't wait in some line in the middle. It has ended.
3. **The user clicks on something.** Now the **whole** program runs again from the first line, this time with the new input.
4. **All ordinary variables begin again** with their first value.
5. **`st.session_state` is the exception.** This is a dictionary that Streamlit keeps for each visitor between the runs.

So the conversation of a chat must be in `st.session_state`. In an ordinary list, it would be empty again after each question.

You can watch this. The following program contains a small page with a button and clicks on it three times, without a browser:

```python
from streamlit.testing.v1 import AppTest

def page():
    import streamlit as st
    variable = 0
    if "saved" not in st.session_state:
        st.session_state.saved = 0
    if st.button("Click"):
        variable += 1
        st.session_state.saved += 1
    st.write(f"variable: {variable}, session_state: {st.session_state.saved}")

app = AppTest.from_function(page).run()
for _ in range(3):
    app.button[0].click().run()
    print(app.markdown[0].value)
```

```text
variable: 1, session_state: 1
variable: 1, session_state: 2
variable: 1, session_state: 3
```

The variable never gets beyond 1, because it's set to 0 again before each click is counted. The line `if "saved" not in st.session_state` is just as important: without it, the program would also reset the saved value with each run. (You can ignore the warning about a missing `ScriptRunContext`. It only appears because there's no browser.)

## 3. The chat

We divide the work into two files. The first one is the assistant. It knows nothing about a page:

```python file=assistant.py
"""assistant.py: answers questions about leave. It knows nothing about the page."""
import anthropic

SYSTEM = """You help employees with questions about annual leave. Use only the policy below.
If the answer isn't in it, say so and name the HR department.

<policy>
Full-time staff get 24 days of annual leave. Up to 5 unused days move to the next year and expire on 31 March.
More than 10 days in a row need the approval of the head of department.
</policy>"""

class NotReachable(Exception):
    """The model didn't answer, whatever the reason."""

def stream_answer(messages: list[dict]):
    client = anthropic.Anthropic(timeout=60, max_retries=2)
    try:
        with client.messages.stream(model="claude-opus-5-6", max_tokens=2000, system=SYSTEM, messages=messages) as stream:
            yield from stream.text_stream
    except anthropic.APIError as error:
        raise NotReachable(str(error)) from error
```

`yield` returns the answer piece by piece, as it arrives ([Iterators and generators](../../03_professional_python/topic_01_advanced_python/01_iterators_and_generators.md)). The key comes from the environment variable, as in [2: Calling LLM APIs](../topic_01_llm_foundations/02_calling_llm_apis.md).

The second file is the page:

```python file=chat.py
import streamlit as st

from assistant import stream_answer

st.title("Questions about leave")

messages = st.session_state.setdefault("messages", [])
for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if question := st.chat_input("Your question"):
    st.chat_message("user").markdown(question)
    messages.append({"role": "user", "content": question})
    answer = st.chat_message("assistant").write_stream(stream_answer(messages))
    messages.append({"role": "assistant", "content": answer})
```

Start it with `python -m streamlit run chat.py`. It looks like this:

```text
+-------------------------------------------------------------+
|  Questions about leave                                      |
|                                                             |
|  [you]        How many days do I have?                      |
|                                                             |
|  [assistant]  Full-time staff get 24 days of annual leave.  |
|               Up to 5 unused days move to the next year.    |
|                                                             |
|  +-------------------------------------------------------+  |
|  | Your question                                       > |  |
|  +-------------------------------------------------------+  |
+-------------------------------------------------------------+
```

**How to read this diagram**

Compare the page with the code, from top to bottom. The order is the same.

1. **The heading** comes from `st.title`.
2. **The conversation so far** comes from the loop. It draws all the old messages again with each run, because the page starts empty each time.
3. **The input field** is always at the bottom, no matter where `st.chat_input` is in the code. It returns `None` until somebody sends a question.
4. **After a question,** the last four lines run: show the question, remember it, show the answer while it arrives, and remember it too.

The model gets the complete list `messages` each time. That's why it understands "And next year?". It doesn't remember anything itself.

`write_stream` does two things. It shows the pieces while they're arriving, and it returns the complete text at the end. If you forget to save this text, the answer disappears with the next click.

## 4. Feedback that helps you

A page for testers has one purpose: you want to learn something. "It's quite good" doesn't help you. You need the question, the answer, and what was wrong with it. So this is the page for the test, with two thumbs, a reason and an error message that people understand:

```python file=app.py
import json
from datetime import UTC, datetime

import streamlit as st

from assistant import NotReachable, stream_answer

REASONS = ["wrong", "something is missing", "too long", "didn't understand me"]

def save(number: int) -> None:
    """Runs when somebody clicks on a thumb or on a reason."""
    messages = st.session_state.messages
    entry = {"time": datetime.now(UTC).isoformat(timespec="seconds"),
             "question": messages[number - 1]["content"], "answer": messages[number]["content"],
             "good": st.session_state[f"thumb_{number}"] == 1, "reason": st.session_state.get(f"reason_{number}")}
    with open("feedback.jsonl", "a", encoding="utf-8") as file:
        file.write(json.dumps(entry) + "\n")

st.title("Questions about leave")
st.caption("A test version. Please check important answers with HR. Your questions and ratings are stored.")

messages = st.session_state.setdefault("messages", [])
for number, message in enumerate(messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            thumb = st.feedback("thumbs", key=f"thumb_{number}", on_change=save, args=[number])
            if thumb == 0:
                st.pills("What was wrong?", REASONS, key=f"reason_{number}", on_change=save, args=[number])

if question := st.chat_input("Your question", max_chars=2000, submit_mode="disable"):
    st.chat_message("user").markdown(question)
    history = [*messages, {"role": "user", "content": question}]
    try:
        answer = st.chat_message("assistant").write_stream(stream_answer(history))
    except NotReachable:
        st.error("The assistant can't be reached at the moment. Please try again in a minute.")
        st.stop()
    st.session_state.messages = [*history, {"role": "assistant", "content": answer}]
    st.rerun()
```

What's new:

- **`st.feedback`** shows two thumbs. It returns 1 for up, 0 for down, and `None` as long as nobody has clicked.
- **`key`** gives each pair of thumbs its own name. There's one under each answer, and Streamlit has to tell them apart.
- **`on_change=save`** calls your function at the moment of the click. The reason only appears after a thumb down. Four finished reasons are clicked on more often than a text field is filled in.
- **`submit_mode="disable"`** blocks the input field while the answer is arriving. Otherwise, a second question would stop the first answer in the middle.
- **`st.stop()`** ends this run. The question isn't saved, so after an error, the history has no gap.
- **`st.rerun()`** starts a new run at once. This draws the new answer in the loop above, now with its thumbs.
- **The caption** says that questions are stored. Never leave this out. People also type personal things into such a page ([Personal data, budgets and audit logs](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)).

After the test, you read `feedback.jsonl`. Sort the bad answers by their cause, and turn them into test cases, as in [12: A first LLM application with simple evals](12_first_llm_app_and_evals.md). A file is enough for five testers on one computer. In a container, it would be gone after a restart. Then the feedback belongs in a database.

## 5. Building blocks that you'll need soon

| You'd like to | Write |
|---|---|
| Show the sources folded up below the answer | `with st.expander("Sources"):` |
| Put settings on the side | `with st.sidebar:` |
| Let the user upload a file | `st.file_uploader("Document", type=["txt", "md"], max_upload_size=2)` |
| Show that the agent is working on a step | `with st.status("Searching in the documents"):` |
| Show a table or a number | `st.dataframe(rows)`, `st.metric("Answers today", 214)` |
| Load something large only once | `@st.cache_resource` above the function |
| Have several pages | `st.navigation([...])` |

Two of them need an explanation.

**An uploaded file is foreign text.** The size in `max_upload_size` is in megabytes. Put the content into the **user's message** and never into the system prompt, because somebody may have hidden instructions in it ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)). The page only shows the question, and the model also gets the document:

```python
def with_document(messages: list[dict], text: str) -> list[dict]:
    first = f"<document>\n{text}\n</document>\n\n{messages[0]['content']}"
    return [{"role": "user", "content": first}, *messages[1:]]

print(with_document([{"role": "user", "content": "What's the notice period?"}], "Notice period: 3 months.")[0]["content"])
```

```text
<document>
Notice period: 3 months.
</document>

What's the notice period?
```

**A cache is shared by all visitors.** As the program runs again each time, you don't want to load a large search index with each click. `@st.cache_resource` (for connections and models) and `@st.cache_data` (for results) make sure that a function only really runs once. But this is where a dangerous mistake lies. Here, two people open the same page, one after the other:

```python
from streamlit.testing.v1 import AppTest

def page():
    import streamlit as st

    @st.cache_data
    def my_tickets():
        return f"3 open tickets of {st.session_state.user}"

    st.write(my_tickets())

for user in ("Asha", "Ben"):
    app = AppTest.from_function(page)
    app.session_state["user"] = user
    print(f"{user} sees:", app.run().markdown[0].value)
```

```text
Asha sees: 3 open tickets of Asha
Ben sees: 3 open tickets of Asha
```

Ben sees Asha's tickets. The cache only knows the function and its arguments. It has already calculated `my_tickets()` once, so it returns the same result to everybody. The solution: whatever the result depends on must be an argument, here `my_tickets(user)`. For data with permissions, it's safest not to use a cache at all.

## 6. Testing without a browser

`AppTest` runs a page like a visitor would: type, click, look. Together with a stand-in for the model, you get tests that take a second and cost nothing:

```python file=test_app.py
import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import assistant

APP = str(Path(__file__).with_name("app.py"))

@pytest.fixture
def sent(monkeypatch, tmp_path):
    """Replaces the model, and remembers what it was sent."""
    calls = []
    def stand_in(messages):
        calls.append(messages)
        yield from ["You have ", "24 days."]
    monkeypatch.setattr(assistant, "stream_answer", stand_in)
    monkeypatch.chdir(tmp_path)
    return calls

def test_the_model_gets_the_whole_conversation(sent):
    app = AppTest.from_file(APP).run()
    app.chat_input[0].set_value("How many days?").run()
    app.chat_input[0].set_value("And next year?").run()
    assert [m["content"] for m in sent[1]] == ["How many days?", "You have 24 days.", "And next year?"]

def test_an_error_is_shown_and_leaves_no_gap(sent, monkeypatch):
    def broken(messages):
        raise assistant.NotReachable("overloaded")
        yield
    monkeypatch.setattr(assistant, "stream_answer", broken)
    app = AppTest.from_file(APP).run()
    app.chat_input[0].set_value("How many days?").run()
    assert "can't be reached" in app.error[0].value
    assert app.session_state["messages"] == []

def test_a_bad_rating_is_saved_with_its_reason(sent, tmp_path):
    app = AppTest.from_file(APP).run()
    app.chat_input[0].set_value("How many days?").run()
    app.feedback[0].set_value(0).run()
    app.pills[0].set_value("wrong").run()
    last = json.loads((tmp_path / "feedback.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert (last["question"], last["good"], last["reason"]) == ("How many days?", False, "wrong")
```

```shell
python -m pytest -q test_app.py
```

```text
...                                                                      [100%]
3 passed in 2.61s
```

This is only so simple because the assistant is in a file of its own. If the call to the model were in the middle of the page, you couldn't replace it. In the second test, the `yield` after `raise` is never reached. It's there because the stand-in has to be a generator like the original.

## 7. Making it available to others

**Protect the key first.** It belongs in an environment variable or in `.streamlit/secrets.toml`, and this file belongs in `.gitignore`. Everything that the program does happens on the server, so visitors never see the key. But they **use** it. A page without a login that's on the internet is an open wallet: anybody who finds the link asks questions at your cost.

**Login.** Streamlit can send visitors to your company's login (`python -m pip install "streamlit[auth]"`). Put these lines at the beginning of the page:

```python skip-run
if not st.user.is_logged_in:
    st.button("Log in", on_click=st.login)
    st.stop()
```

The details of the provider are in `.streamlit/secrets.toml`:

```toml
[auth]
redirect_uri = "https://leave.example.com/oauth2callback"
cookie_secret = "a long random text"
client_id = "..."
client_secret = "..."
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
```

What happens there is explained in [OAuth 2.0, OpenID Connect and SSO](../../10_auth_and_ai_security/topic_01_authentication/05_oauth_and_oidc.md). This tells you **who** somebody is. What the person may see, and how many questions they may ask on a day, is still your job. A limit in `st.session_state` doesn't help, because it's empty again in a new tab. Count in a database, for each user.

**A place to run it.** There are three usual ways:

- **For a demonstration without secret data:** [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) runs a page directly from your GitHub repository. After 12 hours without a visitor, it goes to sleep and has to be woken up by the next one.
- **In the company:** a container ([A good Dockerfile for an AI application](../../11_docker_and_cicd/topic_01_docker/02_dockerfile_for_ai_apps.md)) with this start command:

```dockerfile
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
```

- **On AWS,** this container runs for example on [Fargate](../../12_aws/topic_06_containers_on_aws/27_ecs_fargate.md) behind a load balancer. The address for the health check is `/_stcore/health`.

The browser and the server keep a permanent connection (a WebSocket), and the conversation is in the memory of this one server. This has two consequences for the load balancer: its time limit for quiet connections must be long, and with several containers, each visitor must always come to the same one (sticky sessions). After a restart, all open conversations are gone.

## 8. When is it no longer enough?

| | Streamlit | FastAPI and a web interface of its own |
|---|---|---|
| Who uses it? | Testers, colleagues, a few hundred people | Customers, thousands of people |
| Time for the first version | An hour | Weeks |
| Appearance | Tidy, always similar | Whatever you want |
| Other programs should use it too, for example a mobile app | Not possible | Yes, they call the API |
| Who builds it? | You alone, in Python | Usually together with frontend developers |

There's a good step in between. The assistant moves into an API ([FastAPI with streaming](../../05_fastapi/topic_03_ai_api_patterns/08_async_and_streaming.md)), and the Streamlit page only calls it. Because we've separated the files, you only exchange the content of `assistant.py`. The page remains as it is:

```python
import os

import httpx

class NotReachable(Exception):
    pass

def stream_answer(messages: list[dict]):
    try:
        with httpx.stream("POST", os.environ["ASSISTANT_URL"], json={"messages": messages}, timeout=60) as response:
            response.raise_for_status()
            yield from response.iter_text()
    except httpx.HTTPError as error:
        raise NotReachable(str(error)) from error
```

Login, limits, search and logging are then in one place, the API. Later, a mobile app or a proper web page can use the same API, and your Streamlit page stays on as a tool for the team.

There are similar tools. [Gradio](https://www.gradio.app/) is often used for showing a single model, for example on Hugging Face, and [Chainlit](https://docs.chainlit.io/) specialises in chats. If you know one, you'll learn the others in an afternoon.

## How an AI Engineer uses this

The support assistant has reached 27 of 30 in the test set. The head of support asks: "When can we see it?"

1. **Tuesday:** you build the page from section 4, with the tests. In the sidebar, there's a field for the ticket number, so that the testers can also try real cases.
2. **Wednesday to the Friday of the following week:** five people work with it. In the end, `feedback.jsonl` contains 214 rated answers, 31 of them bad.
3. **You read the 31.** 14 are missing a help text that doesn't exist yet. 9 were too long. 5 were wrong because the search found an old version. In 3 cases, the answer was right, and the person didn't like the rule.
4. **You change** the search and the length, and four new help texts are written. All 31 questions go into the test set, except for the last three.
5. **The decision:** the assistant should later appear directly in the ticket system. That becomes an API. The Streamlit page isn't thrown away. The team now uses it to rate answers of the next version side by side.

What was the most important result? Not the 14 missing texts. Two testers copied whole email threads into the field, with 6,000 words. You'd never have tested that yourself.

## Common mistakes

- Keeping the conversation in an ordinary list and being surprised that it's empty.
- Loading the search index in each run, so that every click takes ten seconds.
- Putting something that depends on the user into a shared cache.
- Publishing a page without a login, with your own key behind it.
- Writing the call to the model, the search and the page into one file of 600 lines that nobody can test.
- Asking for "feedback by email". You then get three polite sentences and no example.
- Showing pictures and links from the model's answer without a check. This is a way in which data can flow out ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)).
- Turning a prototype into a product for customers because "it already works".

## Interview questions with answers

**Question 1: You have an idea for an AI feature. How do you find out within a week whether it's useful?**

**Answer:** I build the smallest version that real users can try: the assistant as a Python module, and a Streamlit page in front of it with a login. On the first day, I create a small test set, so that I don't show anything that's obviously bad. Then about five people from the target group use it with their real work. I store question, answer, rating and reason, and read all the bad ones. After a week, I can say how often it helped, what the main causes of mistakes are, and what the next step would cost.

**Why it matters:** The interviewer wants to see that you learn quickly from users and don't build for three months.

**Real example:** After two days of testing, it turned out that the testers didn't want to chat at all. They wanted a finished suggestion next to the ticket. We'd have built the wrong interface.

**Follow-up:** Why do you still separate the assistant from the page in a prototype? **Answer:** It costs ten minutes. In return, I can test the page without the model and the assistant without the page, and later put an API in front of it without rewriting anything.

---

**Question 2: Your Streamlit prototype is popular. Now 5,000 employees are supposed to use it. What do you change?**

**Answer:** I first look at what would break. The conversations are in the memory of one process, so they're gone after a restart, and several containers need sticky sessions. So the assistant moves into an API with login, permissions, limits for each user and logging, and the conversations move into a database. Whether the page stays with Streamlit depends on the requirements. For an internal tool, it can be enough with several containers. If it has to be part of another application or needs its own design, I'd have a web interface built on the same API.

**Why it matters:** It shows whether you know the difference between a prototype and operation, without throwing away everything that works.

**Real example:** We kept the page for the HR team, who check answers with it, and built the assistant into the intranet for everybody else. Both use the same API.

**Follow-up:** What do you watch out for with caching? **Answer:** The cache of Streamlit is shared by all visitors. Everything that a result depends on has to be an argument, above all the user. I don't cache data with permissions there.

### More questions, short answers

1. **Why does a variable lose its value in Streamlit?** Because the whole program runs again after each click. Only `st.session_state` remains.
2. **What does `write_stream` return?** The complete text, after it has shown the pieces.
3. **How do you test such a page?** With `AppTest` and a stand-in for the model.
4. **Where does the API key belong?** On the server, in an environment variable or `secrets.toml`, never in Git.
5. **What does a login not solve?** Permissions, and limits for each user.

## Try it yourself

Give your support assistant from [12: A first LLM application with simple evals](12_first_llm_app_and_evals.md) a page, or another program that you've written.

1. Build the chat from section 3 and ask two questions in a row, the second of which only makes sense together with the first.
2. Add the ratings from section 4 and one building block from section 5 that suits your program.
3. Write two tests with `AppTest`: a normal question, and a model that can't be reached.
4. Let two people use it while you watch, and don't explain anything. Write down each place where they hesitate.

You're finished when the tests pass and your list from step 4 has at least three points.

## Quick revision

- With each click, the whole program runs from top to bottom.
- `st.session_state` keeps what has to stay, for each visitor.
- Chat: draw the old messages, `st.chat_input`, `write_stream`, save both.
- Rating with a reason, stored with question and answer.
- The cache is shared by everybody. The user must be an argument.
- Assistant and page in separate files.
- Login before the internet, limits in the database.
- A few hundred colleagues: yes. A product for customers: an API with its own interface.

## Quick self-check

1. After the second question, the first answer has disappeared from the page. What was forgotten?
2. A colleague writes `st.session_state.messages = []` at the beginning of the program. What happens?
3. Your page loads a model with 400 MB, and every click takes eight seconds. What do you do?

<details>
<summary>Answers</summary>

1. The answer that `write_stream` returned wasn't saved in `st.session_state`, or the loop that draws the old messages is missing.
2. The conversation is emptied before each run. It may only be created if it doesn't exist yet, for example with `setdefault`.
3. Put the loading into a function with `@st.cache_resource`. It then runs once for all visitors. This is fine here, because the model doesn't depend on the user.

</details>

## Resources

- [Streamlit: build a basic LLM chat app](https://docs.streamlit.io/develop/tutorials/chat-and-llm-apps/build-conversational-apps): the official introduction
- [Streamlit: API reference](https://docs.streamlit.io/develop/api-reference): all the building blocks with examples
- [Streamlit: user authentication](https://docs.streamlit.io/develop/concepts/connections/authentication): login with Google, Microsoft and others
- [Streamlit: scaling and production deployment](https://docs.streamlit.io/deploy/concepts/production-scaling): load balancers, memory, several containers

---

**Practise:** the task for this note is above, under [Try it yourself](#try-it-yourself). [The exercises for Topic 3](exercises/tasks.md) cover the other sub-topics.

**Previous:** [12: A first LLM application with simple evals](12_first_llm_app_and_evals.md) · **Next:** [What RAG is and when to use it (Retrieval-augmented generation)](../../07_rag/topic_01_retrieval_basics/01_rag_overview.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_03_llm_applications/13_streamlit_chat.md)*
