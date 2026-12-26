# NestJS

Conferido em 24/12/2026, para as linhas 11 e 12.

## Faça
- Use 11.2.13 ou 12.7.0, ou mais nova da mesma linha. Antes há queda do processo e desvio de middleware sem login. ([avisos](https://github.com/nestjs/nest/security/advisories))
- Registre `ValidationPipe` global com `whitelist: true` e `forbidNonWhitelisted: true`. Só `whitelist` remove o campo extra em silêncio. ([doc](https://docs.nestjs.com/application/validation))
- DTO é classe com decorador, importada sem `import type`. Interface e genérico somem na compilação e não são validados. ([doc](https://docs.nestjs.com/application/validation))
- Lista no corpo: use `new ParseArrayPipe({ items: MeuDto })`. `MeuDto[]` não valida os itens. ([doc](https://docs.nestjs.com/application/validation))
- Login em guard global com `APP_GUARD` em um módulo. Rota aberta é exceção marcada com decorador próprio. ([doc](https://docs.nestjs.com/guards))
- App híbrido: passe `{ inheritAppConfig: true }` em `connectMicroservice()` e registre os globais antes. Sem isso, guards e pipes globais não valem no microsserviço. ([doc](https://docs.nestjs.com/faq/hybrid-application))
- Limite de taxa: `ThrottlerGuard` global, `@nestjs/throttler` 6.7.0 ou mais novo e armazenamento compartilhado se houver mais de uma instância. ([doc](https://docs.nestjs.com/security/rate-limiting), [aviso](https://github.com/nestjs/throttler/security/advisories/GHSA-5wh8-6fqf-738g))
- Atrás de proxy, informe o endereço dele em `trust proxy` (Express) ou `trustProxy` (Fastify). ([doc](https://docs.nestjs.com/security/rate-limiting))
- Upload: defina `limits.fileSize`, `limits.files` e `limits.parts` no interceptor. O Multer não limita o tamanho por padrão. ([doc](https://docs.nestjs.com/http/file-upload))
- Saída: `@Expose()` em cada campo do DTO e `@SerializeOptions({ type: SaidaDto, excludeExtraneousValues: true })` com `ClassSerializerInterceptor`. ([doc](https://docs.nestjs.com/application/serialization))
- Cabeçalhos: `app.useSecurityHeaders()` a partir da 12.1, ou, antes dela, `helmet` (Express) e `@fastify/helmet` (Fastify). Chame logo depois de `NestFactory.create()`. ([doc](https://docs.nestjs.com/security/helmet))
- Sessão por cookie: `app.enableCsrfProtection()` a partir da 12.1. ([doc](https://docs.nestjs.com/security/csrf))
- Valide o ambiente ao subir com `validationSchema` do `ConfigModule`, sem valor padrão para segredo. ([doc](https://docs.nestjs.com/application/configuration))

## Não faça
- Login ou permissão em middleware com `forRoutes()`. No Fastify houve vários desvios por barra final, `HEAD` e parâmetro vazio. ([aviso](https://github.com/nestjs/nest/security/advisories/GHSA-6v32-fjc9-9qf6), [aviso](https://github.com/nestjs/nest/security/advisories/GHSA-c987-fv5x-hmpg))
- `enableCors()` sem `origin`: libera qualquer origem. `origin: true` com `credentials: true` deixa qualquer site ler com a sessão do usuário. ([doc](https://docs.nestjs.com/security/cors))
- `@IsOptional()` em campo que não aceita nulo: `null` pula os outros validadores. Use `@ValidateIf((_, v) => v !== undefined)`. ([doc](https://docs.nestjs.com/application/validation))
- Confiar em `file.originalname` e `file.mimetype`: vêm do cliente. ([doc](https://docs.nestjs.com/http/file-upload))
- Devolver objeto simples contando com `@Exclude()`: o decorador só vale em instância da classe. ([doc](https://docs.nestjs.com/application/serialization))
- Expor a porta do `Transport.TCP`: ele não autentica ninguém. ([aviso](https://github.com/advisories/GHSA-m8vh-jmq9-5rjg))

## Exemplo
```ts
// errado: middleware por rota e pipe sem lista de campos
// consumer.apply(LoginMiddleware).forRoutes('contas')
// app.useGlobalPipes(new ValidationPipe())
providers: [{ provide: APP_GUARD, useClass: LoginGuard }]
app.useGlobalPipes(
  new ValidationPipe({ whitelist: true, forbidNonWhitelisted: true, transform: true }),
)
```

## Muda entre versões
- 12: pacotes só em ESM. Rodar exige Node 20.19 ou 22.12. ([doc](https://docs.nestjs.com/migration-guide))
- 12: `StandardSchemaValidationPipe` valida com Zod, mas só parâmetro que declara `schema`. ([doc](https://docs.nestjs.com/migration-guide))
- 12: `@nestjs/config` pede Joi 18. Opções do Joi vão em `validationOptions.libraryOptions`. ([doc](https://docs.nestjs.com/migration-guide))
- 12 com Fastify: número em `trustProxy` não confia em proxy nenhum. Passe o endereço. ([doc](https://docs.nestjs.com/security/rate-limiting))
- 12.5: `limits.parts` passa a 1000 e `maxPayload` do `WsAdapter` a 1 MiB. Antes, defina à mão. ([doc](https://docs.nestjs.com/http/file-upload), [doc](https://docs.nestjs.com/websockets/adapter))

## Manual oficial
- Segurança: https://docs.nestjs.com/security/authentication e https://docs.nestjs.com/security/helmet
- Avisos: https://github.com/nestjs/nest/security/advisories
- Versão 11: https://docs.nestjs.com/v11
