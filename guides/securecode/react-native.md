# React Native

Conferido em 02/01/2027, para a linha 0.89. Leia junto `.claude/rules/securecode/mobile.md`. No Expo, veja também o guia do Expo.

## Faça
- Compare todo link recebido (`Linking.getInitialURL()` e `addEventListener('url')`) com uma lista de rotas e formatos aceitos antes de navegar. ([OWASP](https://mas.owasp.org/MASWE/MASVS-PLATFORM/MASWE-0029/))
- Use App Links e Universal Links em fluxo sensível. Outro app pode registrar o mesmo esquema `meuapp://`. ([doc](https://reactnative.dev/docs/security))
- OAuth com PKCE, para o código interceptado não servir a outro app. ([doc](https://reactnative.dev/docs/security))
- Escolha campo a campo o que o Redux ou o cache grava no aparelho. Salvar o estado inteiro leva token e formulário para o `AsyncStorage`, que não é cifrado. ([doc](https://reactnative.dev/docs/security))
- Tire token e dado pessoal do que vai para Sentry, Crashlytics e semelhantes. ([doc](https://reactnative.dev/docs/security))
- Remova `console.*` da versão de loja com `transform-remove-console`. Biblioteca de terceiro também registra. ([doc](https://reactnative.dev/docs/performance))
- Campo de senha: `secureTextEntry` e `autoCorrect={false}`. ([doc](https://reactnative.dev/docs/textinput))
- Esconda saldo e dado pessoal quando o app sai da frente, com `useAppState()`, da 0.89 em diante. Isso reduz a exposição na lista de apps, mas não bloqueia captura de tela. ([0.89](https://reactnative.dev/blog/2026/12/09/react-native-0.89))
- `react-native-webview`: restrinja `originWhitelist` ao seu domínio. O padrão aceita qualquer `http` e `https`. ([doc](https://github.com/react-native-webview/react-native-webview/blob/master/docs/Reference.md))
- Trate `event.nativeEvent.data` do `onMessage` como entrada hostil: interprete, valide com esquema e aceite só ações listadas. ([doc](https://github.com/react-native-webview/react-native-webview/blob/master/docs/Reference.md))
- Guarde as senhas da chave de assinatura em `~/.gradle/gradle.properties` ou no cofre do CI. O guia também cita `android/gradle.properties`, que costuma ir para o repositório. ([doc](https://reactnative.dev/docs/signed-apk-android))
- Mantenha `@react-native-community/cli` em 20.0.0 ou mais novo, ou 19.1.2 e 18.0.1 nas linhas antigas. Antes, o servidor de desenvolvimento permitia executar comando. ([aviso](https://github.com/advisories/GHSA-399j-vxmf-hjvr))

## Não faça
- Pôr segredo em `react-native-config` ou `react-native-dotenv`. O valor vai em texto puro no pacote. ([doc](https://reactnative.dev/docs/security))
- Levar token ou dado pessoal em link do app. ([doc](https://reactnative.dev/docs/security))
- Usar `secureTextEntry` com `multiline`. O texto aparece. ([doc](https://reactnative.dev/docs/textinput))
- Filtrar a WebView só com `onShouldStartLoadWithRequest`. No Android ele não roda na primeira carga. Valide também o `source`. ([doc](https://github.com/react-native-webview/react-native-webview/blob/master/docs/Reference.md), [OWASP](https://mas.owasp.org/MASTG/best-practices/MASTG-BEST-0034/))
- Pôr `setSupportMultipleWindows={false}` ou ligar `allowFileAccess`, `allowUniversalAccessFromFileURLs` e `webviewDebuggingEnabled` na versão de loja. ([doc](https://github.com/react-native-webview/react-native-webview/blob/master/docs/Reference.md))
- Passar segredo em `injectedJavaScriptObject`. A página lê. ([doc](https://github.com/react-native-webview/react-native-webview/blob/master/docs/Reference.md))
- Depender de cookie no `fetch` para sessão. A doc avisa que é instável. ([doc](https://reactnative.dev/docs/network))

## Exemplo
```ts
// errado: navigation.navigate(rota, parametros) com valores vindos do link

const ID = /^[0-9]{1,12}$/

export function lerLink(texto: string) {
  const id = /^https:\/\/app\.exemplo\.com\/pedidos\/([^/?#]+)$/.exec(texto)?.[1]
  if (!id || !ID.test(id)) return null
  return { tela: 'Pedido', id } as const
}
// a tela Pedido busca o registro na API, que confere o dono
```

## Muda entre versões
- 0.87: import de `react-native/Libraries/*` vira erro de tipo, e `InteractionManager` sai. Use `requestIdleCallback`. ([0.87](https://reactnative.dev/blog/2026/08/11/react-native-0.87))
- 0.87: exige Node.js 22.13 ou mais novo e Kotlin 2.0. ([0.87](https://reactnative.dev/blog/2026/08/11/react-native-0.87))
- 0.88: no iOS, o link pode chegar pelo `SceneDelegate`. Repasse ao `RCTLinkingManager` e teste a validação com o app fechado e aberto. ([0.88](https://reactnative.dev/blog/2026/10/16/react-native-0.88))
- 0.89: app novo no iOS usa Swift Package Manager. Revise e versione também a trava de pacotes do Swift. ([0.89](https://reactnative.dev/blog/2026/12/09/react-native-0.89))
- 0.89: `@react-native/community-cli-plugin` precisa estar em `devDependencies`, na mesma versão do `react-native`. ([0.89](https://reactnative.dev/blog/2026/12/09/react-native-0.89))
- 0.89: `blurOnSubmit` sai. Use `submitBehavior` e teste o campo de senha e o envio do formulário. ([0.89](https://reactnative.dev/blog/2026/12/09/react-native-0.89))
- 0.89: no Android, `targetSdk` vai a 37 e o Kotlin mínimo a 2.1. Teste permissões e links. ([0.89](https://reactnative.dev/blog/2026/12/09/react-native-0.89))
- Só as 3 últimas versões menores têm manutenção. ([suporte](https://reactnative.dev/releases/overview))

## Manual oficial
- Segurança: https://reactnative.dev/docs/security
- API TypeScript estrita: https://reactnative.dev/docs/strict-typescript-api
- OWASP: https://mas.owasp.org/MASVS/ e https://mas.owasp.org/MASTG/
