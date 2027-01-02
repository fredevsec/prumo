# Objective-C bem construído

Conferido em 01/01/2027. [Segurança](../securecode/objective-c.md) · [Princípios](README.md)

Código novo para Apple vai em [Swift](swift.md). Este guia serve para manter e isolar o que já existe.

## Faça
- ARC ligado e `-Wall -Wextra -Werror`. Rode o analisador do Xcode.
- Cabeçalho inteiro entre [`NS_ASSUME_NONNULL_BEGIN` e `END`](https://developer.apple.com/documentation/swift/designating-nullability-in-objective-c-apis), com `nullable` onde cabe. Isso também melhora o uso pelo Swift.
- Genérico leve: `NSArray<Carro *> *`.
- Propriedade `copy` para texto, lista e bloco. `readonly` no cabeçalho, `readwrite` só no `.m`.
- Erro esperado por [`NSError **`](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/ErrorHandlingCocoa/CreateCustomizeNSError/CreateCustomizeNSError.html), com domínio próprio. Quem chama confere o retorno, não o erro.
- `weak` no delegado e dança de `weak` e `strong` em bloco guardado.
- Prefixo de três letras em classe e categoria.

## Não faça
- `@throw` para erro esperado. Exceção aqui é defeito de programação e vaza memória sob ARC.
- Escrever em `*erro` sem conferir se é `NULL`.
- Categoria que troca método existente, ou troca de método em tempo de execução.
- Chamar `self.propriedade` dentro de `init` e `dealloc`. Use `_propriedade`.

## Exemplo
```objc
#import <Foundation/Foundation.h>

NS_ASSUME_NONNULL_BEGIN

extern NSErrorDomain const OFCErroDominio;
typedef NS_ERROR_ENUM(OFCErroDominio, OFCErro) { OFCErroNaoEncontrado = 1, OFCErroSemEquipe };

@interface OFCCarro : NSObject
@property (nonatomic, copy, readonly) NSString *identificador;
@property (nonatomic, readonly) BOOL prior;
- (nullable instancetype)initWithIdentificador:(NSString *)identificador;
- (instancetype)init NS_UNAVAILABLE;
- (OFCCarro *)carroPriorizado;
@end

/// Devolve lista nova. Em recusa devolve nil e preenche `erro`.
NSArray<OFCCarro *> *_Nullable OFCPriorizar(NSArray<OFCCarro *> *carros, NSString *identificador, NSUInteger limite, NSError **erro);

NS_ASSUME_NONNULL_END

NSErrorDomain const OFCErroDominio = @"exemplo.oficina";

@implementation OFCCarro

- (nullable instancetype)initWithIdentificador:(NSString *)identificador {
    NSCharacterSet *foraDeDigito = [[NSCharacterSet characterSetWithCharactersInString:@"0123456789"] invertedSet];
    if (identificador.length != 4 || [identificador rangeOfCharacterFromSet:foraDeDigito].location != NSNotFound) return nil;
    if ((self = [super init])) _identificador = [identificador copy];
    return self;
}

- (OFCCarro *)carroPriorizado {
    OFCCarro *novo = [[OFCCarro alloc] initWithIdentificador:self.identificador];
    novo->_prior = YES;
    return novo;
}

@end

static NSArray<OFCCarro *> *_Nullable OFCRecusar(OFCErro codigo, NSString *texto, NSError **erro) {
    if (erro) *erro = [NSError errorWithDomain:OFCErroDominio code:codigo userInfo:@{NSLocalizedDescriptionKey: texto}];
    return nil;
}

NSArray<OFCCarro *> *_Nullable OFCPriorizar(NSArray<OFCCarro *> *carros, NSString *identificador, NSUInteger limite, NSError **erro) {
    NSUInteger ocupadas = 0;
    OFCCarro *alvo = nil;
    for (OFCCarro *carro in carros) {
        if (carro.prior) ocupadas++;
        if ([carro.identificador isEqualToString:identificador]) alvo = carro;
    }
    if (!alvo) return OFCRecusar(OFCErroNaoEncontrado, @"Este carro não está na oficina.", erro);
    if (!alvo.prior && ocupadas >= limite) return OFCRecusar(OFCErroSemEquipe, @"Todas as equipes já têm carro.", erro);

    NSMutableArray<OFCCarro *> *novos = [NSMutableArray arrayWithCapacity:carros.count];
    for (OFCCarro *carro in carros) [novos addObject:carro == alvo ? [carro carroPriorizado] : carro];
    return [novos copy];
}
```

O compilador aceitou a sintaxe e os tipos deste exemplo com um cabeçalho mínimo de teste, mas ele **não foi executado**: faltou um Mac com Foundation. Teste com XCTest antes de reaproveitar.
