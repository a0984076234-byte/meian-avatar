# Architecture and Evaluation

## Request Flow

| Stage | Implementation |
| --- | --- |
| Session | Vue keeps a short transcript for the selected character. Switching characters clears the transcript and ends playback. |
| Retrieval | Django normalizes the last eight turns. Short follow-ups inherit the last user question for retrieval. Alias hits and word or CJK-bigram matches rank up to three references from the selected character pack. |
| Dialogue | An OpenAI-compatible adapter receives the persona, excerpts and recent turns. Offline mode returns a prepared answer from the top reference. Exact private or archival details require an explicitly verified reference field. |
| Speech | A configured MiniMax endpoint returns MP3. In the default setup the browser uses an available speech synthesis voice. |
| Rendering | Three.js maps configured morph names to matching mesh influences. Audio playback controls mouth motion. Independent blinking pauses for reduced-motion users. |

The release returns references used as generation context. Citation accuracy and the fidelity of a simulated historical voice require separate human review. The sample corpus is intentionally small. Research results should report the exact corpus, prompts, backend version, and evaluation protocol.

## Public Evaluation Set

| Scenario | Input | Expected observation |
| --- | --- | --- |
| Retrieval | 谢远定 / 你和梅庵有什么关系？ | The reference card includes 梅庵与团二大. |
| Follow-up | 具体说说, after the previous question | The same evidence remains available. |
| Missing fact | 你的父亲叫什么名字？ | The character says the detail cannot be confirmed. |
| Role isolation | Switch to Echo and ask What do you study? | A different model and transcript appear, and the source is Echo's fictional field notes. |
| Provider failure | Simulate two failed LLM calls | The response indicates a generation interruption with an empty evidence warning. |
| Speech error | Simulate speech HTTP 502 | The UI displays an error while retaining the text response. |

Backend tests use mock providers. The browser smoke test runs against the local API and is independent of production credentials and traffic.
