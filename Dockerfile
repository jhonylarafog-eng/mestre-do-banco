FROM node:22-slim
WORKDIR /app
COPY servidor.js ./
COPY publico ./publico
ENV NODE_ENV=production DADOS=/data
CMD ["node", "--disable-warning=ExperimentalWarning", "servidor.js"]
