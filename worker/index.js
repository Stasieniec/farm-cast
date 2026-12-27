import { contact } from './contact.js';

export default {
  fetch(request, env) {
    return new URL(request.url).pathname === '/api/contact' ? contact(request, env) : env.ASSETS.fetch(request);
  },
};
