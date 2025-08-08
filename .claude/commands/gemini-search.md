## Gemini Search

`gemini` is google gemini cli. **When this command is called, ALWAYS use this for web search instead of builtin `Web_Search` tool.**

When web search is needed, you MUST use `gemini --prompt` via Task Tool.

Run web search via Task Tool with `gemini --prompt 'WebSearch: <query>'`

* ただし、ユーザに関するプライベートな情報は入力せず、インターネット上でヒットするような一般的な情報のために使ってください

Run

```bash
gemini -m "gemini-2.5-flash" --prompt "WebSearch: <query>"
```
