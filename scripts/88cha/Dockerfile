FROM node:22-bookworm-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends chromium fonts-noto-cjk ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

COPY lib.mjs server.mjs 88cha.mjs ./

ENV CHROME_PATH=/usr/bin/chromium \
    CHA88_PROFILE=/profile \
    CHA88_PORT=8866 \
    CHA88_NO_SANDBOX=1

EXPOSE 8866
CMD ["node", "server.mjs"]
