import { analyzeSamples } from './analyzer.js';
self.onmessage = ({ data }) => {
  try {
    const result = analyzeSamples(new Float32Array(data.samples), data.sampleRate);
    self.postMessage({ result });
  } catch (error) {
    self.postMessage({ error: error.message });
  }
};
