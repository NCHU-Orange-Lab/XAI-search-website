/* The build inserts ordered, content-addressed file lists into the HTML.
   A slow transfer can then be retried without downloading the other parts. */
// Share the limit across chapters, abstracts and small lookup tables.
const surveyRequests = (() => {
  const waiting = [];
  let available = 3;
  return async task => {
    if (available) available--;
    else await new Promise(resolve => waiting.push(resolve));
    try {
      return await task();
    } finally {
      if (waiting.length) waiting.shift()();
      else available++;
    }
  };
})();

async function loadSurveyData(paths, progress) {
  const parts = new Array(paths.length);
  const controller = new AbortController();
  let next = 0, done = 0;
  async function read(path) {
    if (controller.signal.aborted) throw new Error("已停止載入");
    for (let attempt = 0; ; attempt++) {
      const request = new AbortController();
      const stop = () => request.abort();
      controller.signal.addEventListener("abort", stop);
      // A slow transfer is healthy while bytes keep arriving. Only time out
      // an idle connection, never time spent waiting for a download slot.
      let timer;
      function resetTimeout() {
        clearTimeout(timer);
        timer = setTimeout(stop, 90000);
      }
      resetTimeout();
      try {
        const response = await fetch(path, {
          signal: request.signal,
          cache: attempt ? "reload" : path.startsWith("data/parts/") ? "force-cache" : "default"
        });
        if (!response.ok) throw new Error("HTTP " + response.status);
        if (!response.body?.getReader) return await response.json();
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let text = "";
        for (;;) {
          resetTimeout();
          const chunk = await reader.read();
          if (chunk.done) break;
          text += decoder.decode(chunk.value, {stream: true});
        }
        return JSON.parse(text + decoder.decode());
      } catch (error) {
        if (controller.signal.aborted) throw error;
        if (attempt) throw new Error(path + " " + (request.signal.aborted ? "連線逾時" : error.message));
      } finally {
        clearTimeout(timer);
        controller.signal.removeEventListener("abort", stop);
      }
    }
  }
  async function worker() {
    while (next < paths.length && !controller.signal.aborted) {
      const index = next++;
      parts[index] = await surveyRequests(() => read(paths[index]));
      if (progress) progress(++done, paths.length);
    }
  }
  try {
    await Promise.all(Array.from({length: Math.min(3, paths.length)}, worker));
  } catch (error) {
    controller.abort();
    throw error;
  }
  if (parts.length === 1) return parts[0];
  if (Array.isArray(parts[0])) return parts.flat();
  return Object.assign(Object.create(null), ...parts);
}
