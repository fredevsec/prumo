---
paths:
  - "**/*.{kt,kts,swift,m,mm,dart,gradle,plist,entitlements}"
  - "**/AndroidManifest.xml"
  - "**/{android,ios,mobile,app-mobile}/**/*"
  - "**/{app.json,app.config.js,app.config.ts,pubspec.yaml,Podfile}"
  - "**/app/src/main/**/*"
  - "**/{App,_layout}.{tsx,jsx,js}"
  - "**/{screens,telas,navigation}/**/*"
  - "**/*.{pbxproj,xcconfig}"
  - "**/{eas.json,proguard-rules.pro}"
---
# Mobile: Android, iOS, React Native e Flutter

Base: OWASP MASVS 2.1 e Mobile Top 10 2024.

O app roda no aparelho de quem pode atacar. Tudo que está nele pode ser lido e mudado. A decisão de segurança fica no servidor, e a API segue `api.md` como se o app não existisse.

## Segredo e armazenamento (MASVS-STORAGE, MASVS-CRYPTO)
- Nenhuma chave secreta dentro do app. Ofuscar não protege. Se a API de terceiro pede segredo, chame pelo seu servidor.
- Chave pública de SDK (mapas, Firebase): restrinja por pacote, assinatura e API no console do provedor. No Firebase, as regras de acesso negam por padrão.
- Guarde token só no lugar certo:

| Plataforma | Use | Não use |
|---|---|---|
| Android | Android Keystore, com AES-GCM e chave não exportável | `SharedPreferences` puro, armazenamento externo |
| iOS | Keychain com `kSecAttrAccessibleWhenUnlockedThisDeviceOnly` | `UserDefaults`, arquivo solto |
| React Native | `react-native-keychain`, `expo-secure-store` | `AsyncStorage` |
| Flutter | `flutter_secure_storage` | `shared_preferences` |

- `androidx.security:security-crypto` está descontinuada. Não comece projeto novo com ela.
- Fora da cópia de segurança, no Android: `allowBackup="false"` **e** `dataExtractionRules` excluindo os dados sensíveis em `<cloud-backup>` e em `<device-transfer>` (Android 12+). No iOS: `isExcludedFromBackup` no arquivo e item do Keychain com `ThisDeviceOnly`.
- Ao sair da conta, apague token, cache, banco local e cookies de WebView. No iOS o Keychain sobrevive à desinstalação: limpe na primeira abertura.

## Rede (MASVS-NETWORK)
- Só HTTPS. Sem `usesCleartextTraffic`, sem `NSAllowsArbitraryLoads` nem exceção de HTTP por domínio. Nunca aceite certificado inválido, nem em teste: nada de `TrustManager` vazio, `badCertificateCallback` que devolve `true` ou `URLSession` que aceita qualquer desafio. Para testar, no Android use `debug-overrides`. No iOS e no Flutter, instale a CA de teste só no aparelho de teste.
- Fixar certificado (pinning) só com chave reserva e plano de troca. Mal feito, derruba o app de todos.

## Entrada no app (MASVS-PLATFORM)
- Android: `exported="false"` por padrão. `true` só na tela inicial e no componente que precisa ser aberto de fora (App Link, retorno do OAuth), sempre tratando a `Intent` como entrada não confiável. Serviço, receptor ou provedor exportado exige permissão `signature` ou a permissão do sistema que o chama. Provedor de arquivo com caminho mínimo e permissão temporária. `PendingIntent` com `FLAG_IMMUTABLE` e `Intent` explícita.
- Link que abre o app é entrada de fora: valide cada parâmetro e nunca execute ação sensível direto dele. Prefira App Links e Universal Links verificados. Esquema próprio (`meuapp://`) pode ser tomado por outro app.
- WebView: só domínio próprio, JavaScript desligado se não precisar, sem acesso a arquivo, sem ponte exposta a página de fora. Em erro de certificado, cancele. Link externo abre no navegador.
- Login por OAuth: navegador do sistema (Custom Tabs, `ASWebAuthenticationSession`) com PKCE. Nunca em WebView.
- Tela com dado sensível: `FLAG_SECURE` no Android, cobertura ao ir para segundo plano no iOS. Campo de senha sem sugestão do teclado. Copiar com expiração.
- Notificação não mostra código, saldo nem dado pessoal na tela bloqueada.

## Biometria (MASVS-AUTH)
- Biometria que só devolve `true` é contornável. Ligue a uma chave: `BiometricPrompt` com `CryptoObject` no Android, item do Keychain com `.biometryCurrentSet` no iOS.
- Operação sensível é confirmada também no servidor.

## Código e versão (MASVS-CODE)
- `targetSdk` atual e versão mínima ainda com correção. Tenha como obrigar a atualização.
- Versão de loja: sem depuração, com R8, sem log de dado, sem endereço de teste.
- Atualização remota de código (CodePush, EAS Update): só com assinatura.
- Chave de assinatura fora do repositório e com cópia segura.

## Resistência (MASVS-RESILIENCE), só para app de risco alto
- Play Integrity e App Attest, sempre conferidos no servidor. Detecção de root é sinal, não barreira.

## Privacidade (MASVS-PRIVACY)
- Peça permissão só na hora do uso e funcione sem ela quando der. Prefira o seletor de fotos do sistema ao acesso à galeria inteira.
- Declare os dados na App Store e no Google Play, inclusive os coletados por SDK. Confira o que cada SDK envia.

## Teste de abuso
Chamar a API sem o app, trocar o identificador do usuário, abrir o link com parâmetro malicioso, ler os arquivos do app depois de sair, usar proxy com certificado não confiável pelo aparelho (deve falhar sempre, e com a CA instalada e confiada só falha se houver pinning) e procurar segredo dentro do APK ou IPA.
