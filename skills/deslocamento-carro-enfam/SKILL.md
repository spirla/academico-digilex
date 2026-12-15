---
name: deslocamento-carro-enfam
description: Prepara pedidos de restituição de deslocamento terrestre em veículo próprio para atividades da ENFAM (IN Enfam n. 4/2025, art. 7º), organiza comprovantes de pedágio e combustível em PDF único e redige o requerimento em prosa corrida.
---

# Restituição de deslocamento em veículo próprio (ENFAM)

Esta skill prepara a prestação de contas e o pedido de ressarcimento de deslocamento terrestre em veículo próprio para atividades da ENFAM, nos termos do **art. 7º, *caput* e § 1º, da Instrução Normativa Enfam n. 4, de 8 de janeiro de 2025**. Nenhum dado pessoal fica no plugin: leia tudo do cadastro privado em `cadastro-passagens-enfam.md` e da agenda do curso no segundo cérebro acadêmico.

1. **Leia o cadastro privado e a agenda.** Localize a pasta privada indicada nas [orientações acadêmicas](../../references/orientacoes-academicas.md) (ou a pasta indicada pelo pesquisador). Extraia de `cadastro-passagens-enfam.md` nome completo, CPF, cargo/órgão, dados bancários, telefone, e-mail, tag de pedágio/placa e trajeto terrestre habitual. Extraia da agenda da disciplina as datas das aulas presenciais.
2. **Processe e classifique os comprovantes.** Se houver imagens `.heic` ou `.heif`, converta-as para `.jpg` para inspeção visual. Classifique cada comprovante por disciplina/viagem, separando extratos de pedágio (identificando praças, datas, sentidos e eventuais estornos) e cupons fiscais de combustível (excluindo itens não combustíveis do somatório).
3. **Gere o PDF organizado.** Monte um manifesto JSON por viagem e execute `scripts/gerar_pdf_restituicao.py --manifest <manifest.json>`. O script gera folha de rosto com quadros-resumo, extratos de pedágio lado a lado e cupons fiscais rotacionados na vertical. Salve o PDF na pasta de produção indicada pelo pesquisador ou pelas regras do projeto (fora do plugin e do vault de consulta).
4. **Redija o requerimento em prosa corrida.** Preencha [references/template-restituicao-veiculo-proprio.md](references/template-restituicao-veiculo-proprio.md) de forma objetiva, informando trajeto, datas, quilometragem de referência ou declarada, base de cálculo do art. 7º, § 1º, da IN Enfam n. 4/2025 (quilometragem × média da gasolina comum ÷ 10 km/litro + pedágios comprovados), total de pedágios, dados bancários e menção ao pedido prévio registrado no formulário de passagens e diárias, quando aplicável.
