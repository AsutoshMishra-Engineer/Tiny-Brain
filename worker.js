// Tiny Brains Cloudflare Worker
// Serves static assets from /web and provides an /ai-fallback endpoint
// powered by Cloudflare Workers AI (free tier) for questions the local
// knowledge base cannot answer.

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Handle AI fallback endpoint
    if (url.pathname === "/ai-fallback" && request.method === "POST") {
      return handleAIFallback(request, env);
    }

    // Everything else: serve static assets from /web
    return env.ASSETS.fetch(request);
  },
};

async function handleAIFallback(request, env) {
  // CORS headers for cross-origin requests from the frontend
  const corsHeaders = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
  };

  if (request.method === "OPTIONS") {
    return new Response(null, { headers: corsHeaders });
  }

  try {
    const { prompt, user_name, history } = await request.json();

    if (!prompt || typeof prompt !== "string" || prompt.trim().length === 0) {
      return new Response(
        JSON.stringify({ error: "Prompt is required." }),
        { status: 400, headers: { ...corsHeaders, "Content-Type": "application/json" } }
      );
    }

    const cleanPrompt = prompt.trim().slice(0, 800);
    // Earlier turns of the same chat (at most 12 messages, each trimmed), so follow-up questions
    // are answered in the context of the current topic. Only user/assistant text is accepted.
    const priorTurns = Array.isArray(history)
      ? history
          .filter((m) => m && (m.role === "user" || m.role === "assistant") && typeof m.content === "string" && m.content.trim())
          .slice(-12)
          .map((m) => ({ role: m.role, content: m.content.trim().slice(0, 1200) }))
      : [];

    // Build a focused system prompt for an engineering assistant
    const systemPrompt = [
      "You are Tiny Brains, a focused programming and engineering assistant built for students.",
      "Rules you must always follow:",
      "1. Answer in clear, plain English. No emojis.",
      "2. For coding questions: provide a brief explanation (2-3 sentences), then a single working code block, then a short note on time and space complexity.",
      "3. For theory questions: provide a clear explanation in 3-6 sentences with key points as a bulleted list.",
      "4. For greetings or casual messages: respond warmly and briefly as a helpful assistant.",
      "5. Keep answers concise and practical. Do not write essays.",
      "6. If you are not confident in an answer, say so honestly.",
      "7. Earlier messages of this chat are included. Treat short follow-up questions as being about the current topic of the conversation.",
      user_name ? `8. The user's name is ${user_name}. Use it naturally when appropriate.` : "",
    ].filter(Boolean).join("\n");

    let completion = "";
    let modelUsed = "qwen2.5-coder-32b";

    try {
      const response = await env.AI.run("@cf/qwen/qwen2.5-coder-32b-instruct", {
        messages: [
          { role: "system", content: systemPrompt },
          ...priorTurns,
          { role: "user", content: cleanPrompt },
        ],
        max_tokens: 1024,
        temperature: 0.3,
      });
      completion = (response.response || "").trim();
    } catch (primaryErr) {
      console.warn("Primary model failed, trying fallback model:", primaryErr);
      const fallbackResponse = await env.AI.run("@cf/meta/llama-3.3-70b-instruct-fp8-fast", {
        messages: [
          { role: "system", content: systemPrompt },
          ...priorTurns,
          { role: "user", content: cleanPrompt },
        ],
        max_tokens: 1024,
        temperature: 0.3,
      });
      completion = (fallbackResponse.response || "").trim();
      modelUsed = "llama-3.3-70b";
    }

    if (!completion) {
      return new Response(
        JSON.stringify({
          completion: "I could not generate a response for that question right now. Please try rephrasing it.",
          source: "ai_fallback",
          model: modelUsed,
        }),
        { status: 200, headers: { ...corsHeaders, "Content-Type": "application/json" } }
      );
    }

    return new Response(
      JSON.stringify({
        completion: completion,
        source: "ai_fallback",
        model: modelUsed,
      }),
      { status: 200, headers: { ...corsHeaders, "Content-Type": "application/json" } }
    );
  } catch (err) {
    console.error("AI fallback error:", err);
    return new Response(
      JSON.stringify({
        completion: "The AI assistant is temporarily unavailable. Please try again in a moment.",
        source: "ai_error",
        error: err.message || "Unknown error",
      }),
      { status: 500, headers: { ...corsHeaders, "Content-Type": "application/json" } }
    );
  }
}
