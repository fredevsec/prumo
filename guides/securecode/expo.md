# Expo

Conferido em 24/12/2026, para o SDK 58 (React Native 0.88). Leia junto `.claude/rules/securecode/mobile.md`.

## Faça
- `expo-secure-store`: grave token com `keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY`. O padrão `WHEN_UNLOCKED` pode migrar para outro aparelho pelo backup. ([doc](https://docs.expo.dev/versions/v58.0.0/sdk/securestore/))
- Para endurecer item antigo, regrave passando a opção. Sem ela, o item mantém a regra anterior. ([doc](https://docs.expo.dev/versions/v58.0.0/sdk/securestore/))
- `requireAuthentication: true` em segredo de alto valor, com `try/catch`. Mudou a biometria, o valor se perde: peça login de novo. ([doc](https://docs.expo.dev/versions/v58.0.0/sdk/securestore/))
- Backup próprio no Android: exclua `SecureStore` do domínio `sharedpref` e ponha `configureAndroidBackup: false`. ([doc](https://docs.expo.dev/versions/v58.0.0/sdk/securestore/))
- Assine o EAS Update: `codeSigningCertificate` e `codeSigningMetadata` no app config, e publicação com `eas update --private-key-path`. Exige plano Production ou Enterprise. ([doc](https://docs.expo.dev/eas-update/code-signing/))
- Gere a chave privada fora do repositório e guarde em cofre. Trocou o certificado, mude o `runtimeVersion` e gere novo build. ([doc](https://docs.expo.dev/eas-update/code-signing/))
- Rode `npx expo config --type public` e confira o que vai embutido no app. `extra` vai inteiro. ([doc](https://docs.expo.dev/workflow/configuration/))
- Segredo de build no EAS: visibilidade `secret`. Isso não protege valor que acaba dentro do app. ([doc](https://docs.expo.dev/eas/environment-variables/))
- Chave de terceiro fica em rota `+api.ts`, com login e permissão conferidos nela. ([doc](https://docs.expo.dev/router/web/api-routes/))
- App Links: `intentFilters` com `autoVerify: true` e `assetlinks.json` no domínio. iOS: `associatedDomains`. ([Android](https://docs.expo.dev/linking/android-app-links/), [iOS](https://docs.expo.dev/linking/ios-universal-links/))
- `expo-auth-session`: mantenha `usePKCE` (já é o padrão) e troque o código no servidor se o provedor exigir segredo. ([doc](https://docs.expo.dev/versions/v58.0.0/sdk/auth-session/))
- Tela sensível: `usePreventScreenCapture()` e, no iOS, `enableAppSwitcherProtectionAsync()`. ([doc](https://docs.expo.dev/versions/v58.0.0/sdk/screen-capture/))

## Não faça
- Segredo em `EXPO_PUBLIC_*`. Fica em texto puro no app. ([doc](https://docs.expo.dev/guides/environment-variables/))
- Importar módulo com segredo em arquivo de tela. Só o que é usado apenas por `+api.ts` fica fora do pacote. ([doc](https://docs.expo.dev/router/web/api-routes/))
- Tratar `Stack.Protected` como permissão. Ele só controla a navegação no cliente. ([doc](https://docs.expo.dev/router/advanced/protected/))
- `disableAntiBrickingMeasures: true` em produção. Quem publicar uma atualização maliciosa pode prender o app nela. ([doc](https://docs.expo.dev/eas-update/override/))
- `clientSecret` em `expo-auth-session`. Não há lugar seguro para ele no app. ([doc](https://docs.expo.dev/versions/v58.0.0/sdk/auth-session/))
- `usesCleartextTraffic: true` em `expo-build-properties`. Libera HTTP sem cifra. ([doc](https://docs.expo.dev/versions/v58.0.0/sdk/build-properties/))

## Exemplo
```ts
// errado: fetch(url, { headers: { chave: process.env.EXPO_PUBLIC_CHAVE_MAPA } })

// src/app/mapa+api.ts (roda no servidor)
export async function GET(request: Request) {
  const usuario = await conferirToken(request)
  if (!usuario) return new Response(null, { status: 401 })
  return Response.json(await buscarMapa(process.env.CHAVE_MAPA))
}
```

## Muda entre versões
- SDK 58: `.env.staging` e `.env.test` não são mais lidos, e build `Staging` usa os valores de produção. Confira para qual API cada build aponta. ([mudanças](https://expo.dev/changelog/sdk-58))
- SDK 58: R8 ligado por padrão no modelo Android. Teste a versão de loja. ([mudanças](https://expo.dev/changelog/sdk-58))
- SDK 58: `web.output: "server"` renderiza a cada pedido. ([migração](https://docs.expo.dev/router/migrate/sdk-57-to-58/))
- SDK 58: a impressão digital `balanced` olha nome e versão do módulo nativo, não os arquivos. Se você altera `node_modules`, revise o `runtimeVersion`. ([guia](https://expo.dev/blog/how-to-upgrade-to-sdk-58))

## Manual oficial
- Login: https://docs.expo.dev/guides/authentication/
- Assinatura: https://docs.expo.dev/eas-update/code-signing/
- OWASP: https://mas.owasp.org/MASVS/
