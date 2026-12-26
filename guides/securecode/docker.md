# Docker com imagem Node

Conferido em 24/12/2026, para as imagens oficiais `node` 20 a 26.

## Faça
- Use só linha LTS com suporte: 22, 24 ou 26. Linhas 20, 21, 23 e 25 já acabaram. ([Node](https://nodejs.org/en/about/previous-releases))
- Na linha 26, use 26.15.1 ou mais nova. Antes disso, `JSON.parse()` pode corromper memória e executar código. ([aviso](https://nodejs.org/en/blog/vulnerability/december-2026-json-parse-vulnerability))
- Fixe a base com tag e digest: `node:24.24.0-slim@sha256:...`. Atualize o digest por PR automático. ([doc](https://docs.docker.com/build/building/best-practices/))
- Refaça a imagem com frequência usando `docker build --pull --no-cache`. Digest parado também para de receber correção. ([doc](https://docs.docker.com/build/building/best-practices/))
- Construa em etapas. A final recebe só o necessário, por `COPY --from`. ([doc](https://docs.docker.com/build/building/best-practices/))
- Rode como o usuário `node` da imagem oficial, uid 1000: `USER 1000`. ([doc](https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md))
- Inicie com `CMD ["node","servidor.js"]` e `docker run --init`. O Node não foi feito para ser o PID 1. ([doc](https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md))
- Defina `NODE_ENV=production` na etapa final. ([doc](https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md))
- Passe segredo de build com `docker build --secret id=npm,src=...` e leia com `RUN --mount=type=secret,id=npm`. O arquivo aparece em `/run/secrets/npm` só durante a instrução. ([doc](https://docs.docker.com/build/building/secrets/))
- Ponha `# check=error=true` no topo do Dockerfile. A checagem `SecretsUsedInArgOrEnv` passa a parar o build. ([checks](https://docs.docker.com/build/checks/), [regra](https://docs.docker.com/reference/build-checks/secrets-used-in-arg-or-env/))
- Baixe arquivo remoto com `ADD --checksum=sha256:...`. Para arquivo local, use `COPY`. ([doc](https://docs.docker.com/build/building/best-practices/))
- Rode com `--read-only --tmpfs /tmp --cap-drop all --security-opt=no-new-privileges` e limite de memória. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html))
- Publique porta interna só no host: `-p 127.0.0.1:8080:8080`. ([doc](https://docs.docker.com/engine/network/port-publishing/))

## Não faça
- `ARG` ou `ENV` com token. O valor fica na imagem, mesmo apagado em outra camada. ([doc](https://docs.docker.com/build/building/secrets/))
- `CMD ["npm","start"]`. O npm engole `SIGTERM` e o processo não encerra direito. ([doc](https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md))
- `-p 8080:8080` em serviço interno. Abre em todas as interfaces e o Docker passa por cima do UFW. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html))
- Montar `/var/run/docker.sock`, mesmo como leitura. Dá controle do host. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html))
- `--privileged`. Entrega todas as capacidades do kernel. ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html))
- Segredo em `--build-arg` com proveniência `mode=max`. O valor vai para o atestado. ([doc](https://docs.docker.com/build/metadata/attestations/slsa-provenance/))
- Confiar só no `.dockerignore` da raiz. Um `api.Dockerfile.dockerignore` ao lado do Dockerfile vale no lugar dele. ([doc](https://docs.docker.com/build/concepts/context/))

## Exemplo
```dockerfile
# syntax=docker/dockerfile:1
# check=error=true
FROM node:24.24.0-slim@sha256:<digest> AS build
WORKDIR /app
COPY package.json package-lock.json ./
# errado: ARG NPM_TOKEN
RUN --mount=type=secret,id=npm,target=/root/.npmrc npm ci --ignore-scripts
# pacote que precisa compilar: RUN npm rebuild <pacote>, sem o segredo montado
COPY . .
RUN npm run build && npm prune --omit=dev

FROM node:24.24.0-slim@sha256:<digest>
ENV NODE_ENV=production
WORKDIR /app
COPY --from=build /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
USER 1000
CMD ["node","dist/servidor.js"]
```

## Muda entre versões
- Node 26: a imagem não traz mais o Yarn 1. Se precisar, instale de forma explícita. ([doc](https://github.com/nodejs/docker-node/blob/main/README.md))
- Tags `current*` da imagem estão descontinuadas. ([doc](https://github.com/nodejs/docker-node/blob/main/README.md))
- `alpine` usa musl. Em amd64 o suporte do Node é experimental. Para produção, prefira a base Debian (`slim`). ([doc](https://github.com/nodejs/docker-node/blob/main/README.md))
- Docker Engine antes da 28.0.0: porta publicada em `127.0.0.1` ainda podia ser alcançada pela mesma rede local. ([doc](https://docs.docker.com/engine/network/port-publishing/))

## Manual oficial
- [Boas práticas de build](https://docs.docker.com/build/building/best-practices/)
- [Segredos no build](https://docs.docker.com/build/building/secrets/)
- [Boas práticas da imagem Node](https://github.com/nodejs/docker-node/blob/main/docs/BestPractices.md)
- [OWASP Docker Security](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)
