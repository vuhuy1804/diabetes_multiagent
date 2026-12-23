import base from './vite.config.js';
export default { ...base, define: { ...base.define, 'import.meta.env.VITE_API_BASE_URL': JSON.stringify('') }, server: { ...base.server, port: 5177,
  proxy: { '/api': { target: 'http://127.0.0.1:5017', changeOrigin: true } } } };
