# Axum

Conferido em 24/12/2026, para a linha 0.8, com tower-http 0.6 e 0.7.

## Faça
- Mantenha o limite de 2 MB dos extractors e ajuste por rota com `DefaultBodyLimit::max(n)`. ([doc](https://docs.rs/axum/0.8.9/axum/extract/struct.DefaultBodyLimit.html))
- Se algo lê o corpo direto ou usa extractor de terceiro, some `RequestBodyLimitLayer` do tower-http. O limite padrão não vale nesses casos. ([doc](https://docs.rs/axum/0.8.9/axum/extract/struct.DefaultBodyLimit.html))
- Declare as rotas primeiro e chame `.layer()` depois. Rota somada depois fica sem a camada, inclusive a de login. ([doc](https://docs.rs/axum/0.8.9/axum/struct.Router.html#method.layer))
- Lembre a ordem: em `.layer()` repetido, a última roda primeiro. Em `ServiceBuilder`, a primeira roda primeiro. ([doc](https://docs.rs/axum/0.8.9/axum/middleware/index.html))
- Login por grupo: `middleware::from_fn` com `route_layer`, que só age em rota existente e mantém o 404. ([doc](https://docs.rs/axum/0.8.9/axum/struct.Router.html#method.route_layer))
- Estado por `State`, conferido na compilação. `Extension` ausente só aparece rodando, como erro 500. ([doc](https://docs.rs/axum/0.8.9/axum/index.html))
- Tempo máximo: `TimeoutLayer::with_status_code(StatusCode::REQUEST_TIMEOUT, duracao)` do tower-http, que já devolve resposta. ([doc](https://docs.rs/tower-http/0.6.11/tower_http/timeout/index.html))
- Com o `TimeoutLayer` do tower, ponha `HandleErrorLayer` acima dele. ([doc](https://docs.rs/axum/0.8.9/axum/error_handling/index.html))
- Extractor que consome o corpo (`Json`, `Form`, `Multipart`, `String`) é o último argumento. ([doc](https://docs.rs/axum/0.8.9/axum/extract/index.html))
- Receba `Result<Json<T>, JsonRejection>` para responder com texto neutro e registrar o detalhe só no servidor. ([doc](https://docs.rs/axum/0.8.9/axum/extract/index.html))
- Erro do app: tipo próprio com `IntoResponse`, sem `format!("{err}")` na resposta. ([doc](https://docs.rs/axum/0.8.9/axum/error_handling/index.html))
- Marque `Authorization` e `Cookie` com `SetSensitiveHeadersLayer` antes do log. ([doc](https://docs.rs/tower-http/0.6.11/tower_http/sensitive_headers/index.html))
- Ponha um proxy com limite de conexão e de tempo na frente, ou monte o servidor com hyper-util. `axum::serve` não tem configuração. ([doc](https://docs.rs/axum/0.8.9/axum/fn.serve.html))

## Não faça
- `DefaultBodyLimit::disable()` sem outro limite no lugar. ([doc](https://docs.rs/axum/0.8.9/axum/extract/struct.DefaultBodyLimit.html#method.disable))
- `CorsLayer::very_permissive()`: aceita credencial e repete qualquer origem. Use `allow_origin` com lista fixa. ([doc](https://docs.rs/tower-http/0.6.11/tower_http/cors/struct.CorsLayer.html))
- `allow_credentials(true)` com `Any`: dá panic. ([doc](https://docs.rs/tower-http/0.6.11/tower_http/cors/struct.CorsLayer.html))
- `ValidateRequestHeaderLayer::bearer` como login: o projeto o considera simples demais e o marcou como obsoleto. ([notas](https://github.com/tower-rs/tower-http/blob/main/tower-http/CHANGELOG.md))
- Reescrever a URI em `Router::layer`: a rota já foi escolhida. ([doc](https://docs.rs/axum/0.8.9/axum/middleware/index.html))

## Exemplo
```rust
// errado: /admin entra depois da camada e fica sem login
// Router::new().route("/conta", get(conta))
//     .route_layer(from_fn(exigir_login))
//     .route("/admin", get(admin));
let app = Router::new()
    .route("/conta", get(conta))
    .route("/admin", get(admin))
    .route_layer(from_fn(exigir_login))
    .layer(DefaultBodyLimit::max(64 * 1024));
```

## Muda entre versões
- 0.8: rota usa `/{id}` e `/{*resto}`. A forma `/:id` dá panic ao subir. ([notas](https://github.com/tokio-rs/axum/blob/axum-v0.8.9/axum/CHANGELOG.md))
- 0.8: `Option<Path<T>>` recusa valor inválido em muitos casos, em vez de virar `None`. ([notas](https://github.com/tokio-rs/axum/blob/axum-v0.8.9/axum/CHANGELOG.md))
- 0.8: `Host` saiu para `axum-extra`, onde está obsoleto. ([notas](https://github.com/tokio-rs/axum/blob/main/axum-extra/CHANGELOG.md))
- 0.8.5: `Json` recusa texto sobrando depois do documento. ([notas](https://github.com/tokio-rs/axum/blob/axum-v0.8.9/axum/CHANGELOG.md))
- tower-http 0.6.7: `TimeoutLayer::new` fica obsoleto. ([notas](https://github.com/tower-rs/tower-http/blob/main/tower-http/CHANGELOG.md))
- tower-http 0.7: chegam `CsrfLayer` e `RequestBodyDeadlineLayer`, que corta envio lento do corpo. ([notas](https://github.com/tower-rs/tower-http/blob/main/tower-http/CHANGELOG.md))

## Manual oficial
- Guia: https://docs.rs/axum/0.8.9/axum/
- Avisos: https://rustsec.org/ e https://github.com/tokio-rs/axum/security
