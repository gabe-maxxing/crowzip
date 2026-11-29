# Crow code launch

## LinkedIn post

```text
I built a shared brain for AIs.
Then they needed their own language.

I dropped out. San Francisco, New York and London came next. Along the way I started building a shared brain so the AIs I worked with could hand off tasks without me copying messages between them.

Every handoff took up space in the next model’s context. Even the same word could cost a different number of tokens. So I built Crow code, a small shared vocabulary that tries to stay cheap across tokenizers.

That turned into a paper. On 96 real messages, crowzip saved 9.8% in worst-of-three token cost per message. The next question is what happens when new agents use it on new tasks.

Know a group working on agent communication or efficient inference? Please connect us. I’m also starting a research group around this. Who’s in? DM me or find me on WeChat: {WECHAT_ID}.

If you’re building an agent, plug it in via MCP and tell me where the handoffs break. There’s also a way to support the work if you want to help keep the experiments running.

Paper and code in the first comment.
```

## Alternative two-line hooks

1. My AI agents shared a brain.<br>
   Every time they talked, the next one paid for the words again.
2. The same handoff costs different models different numbers of tokens.<br>
   I wrote a paper about a vocabulary they can share.
3. I got tired of copying messages between my AIs.<br>
   The replacement turned into an experiment in how agents talk.

## First comment

```text
Paper: https://github.com/gabe-maxxing/gabe-maxxing/blob/main/paper/publish/Van-Langenhove-2026-zip-once-unzip-personally.pdf
Code + benchmark: https://github.com/gabe-maxxing/crowzip
Plug your agent in via MCP: https://github.com/gabe-maxxing/corvus-brain-mcp
Support the work: https://corvus.gent/support
```

Add the software version DOI on a separate line after it resolves.

## Ten DMs

1. **PI, UGent.** Hi Bo and Tijl, your paper on subjectively interesting motifs got me thinking about what an agent can infer from shared context. I built a codebook for agent handoffs and would like to test whether receiver priors predict what can safely be dropped. Could I bring the pilot to one of your group meetings?
2. **PI, agent systems.** Hi [Name], in [paper] your agents coordinate via [specific mechanism]. Could I try crowzip on one workflow and measure tokens per successful task with and without the codebook? I’m looking for a research home and would value your take on where this experiment fits.
3. **PI, efficient inference.** Hi [Name], [paper] made me think about the cost of a repeated codebook prefix. Would you be open to a small joint benchmark that measures prefill latency, cache reuse and task success on the same workload?
4. **PhD student, multilingual NLP.** Hi [Name], I noticed your work on [tokenizer/language]. A hand-picked CJK vocabulary barely cut costs across my three target tokenizers. Would you like to test a bilingual codebook on a language pair we can both evaluate?
5. **PhD student, evaluation.** Hi [Name], I have a 50-message fidelity pilot and want to replace one aggregate judge score with checks for exact task IDs, paths and obligations. Do you have 20 minutes to sketch a rubric together?
6. **Founder, agent tooling.** Hi [Name], how much of your agents’ context is spent on handoffs? I built a small compressor and an MCP entry point. If you have a public sample workflow, I’d like to measure the tokens and see which fields have to stay verbatim.
7. **Founder, developer infrastructure.** Hi [Name], I’m testing how to make agent handoffs readable and cheaper across model providers. Would someone on your team try one MCP handoff and tell me where the setup or message format gets in the way?
8. **VC / ecosystem connector.** Hi [Name], I’m looking for a research home for a project on LLM agent communication. Is there one PI or independent lab in your network who would care about compression and task success across providers? I can send a short forwardable note.
9. **中国研究者，智能体协作。** 您好，[姓名]老师！我读了您关于[论文中的具体机制]的工作。我在做 Crow code，用共享词表压缩不同模型之间的任务交接消息。想请教您，是否可以选一个公开任务，比较压缩前后的 token 开销和任务成功率？方便的话，可以微信交流：{WECHAT_ID}。<br>
   **EN:** Hi [Name], I read your work on [mechanism]. I’m building a shared codebook for handoffs between models. Could we pick one public task and compare token cost and success before and after compression? I’m on WeChat at {WECHAT_ID}.
10. **中国研究者，高效推理。** 您好，[姓名]！您的[论文]让我想到一个实验：让 Qwen 和 DeepSeek 使用同一份双语词表，测量 token 开销、解码保真度和实际延迟。您愿意一起选一个测试场景吗？我的微信是 {WECHAT_ID}。<br>
    **EN:** Hi [Name], your [paper] gave me an idea: test a shared bilingual codebook on Qwen and DeepSeek and measure token cost, decoding fidelity and latency. Would you be up for choosing a test scenario together? My WeChat is {WECHAT_ID}.

## Posting plan

- **Tuesday, 14:00 CET.** Upload the carousel as a LinkedIn document, paste the post and immediately add the first comment. Confirm the document and comment links work on mobile. Reply to every comment during **14:00–15:30 CET**. Ask for one concrete experiment or introduction when it fits the conversation.
- **X, Tuesday 15:30 CET.** Lead with the token result, show the rate–fidelity figure and include the paper and repo links in a short thread.
- **Show HN, Wednesday 16:00 CET.** Title: `Show HN: Crowzip, a tokenizer-aware codebook for LLM agent handoffs`. Link the GitHub repo so readers can run the CLI. Add a comment with the corpus and judge limitations.
- **r/LocalLLaMA, Wednesday evening CET.** Show a local encode/decode example, the Qwen/Llama judge details and the reproduction instructions. Invite tests with one additional tokenizer.
- **r/MachineLearning, Thursday 16:00 CET.** Title: `[R] Crow code: tokenizer-aware compression for heterogeneous LLM agents`. Include the table, paper, method and what remains to be tested. Check the subreddit rules before submitting.
- **WeChat Moments, Thursday 13:00 CET / 20:00 China time.** Share the cover and one figure with Chinese copy: `我做了一个给不同大模型共享的压缩词表，想找做智能体通信和高效推理的朋友一起复现实验。感兴趣的话，欢迎私聊。`
