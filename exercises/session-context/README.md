# DRIFT by MINDS · Uma medida semanal, dois treinos / One weekly assessment, two sessions

## Português

Na segunda-feira, a mesma atleta fictícia treina às 8h e às 16h. Responde à BRUMS antes de cada treino. A aplicação semanal do RESTQ-Sport-36 ainda está vigente nos dois horários. Quem lê a segunda sessão encontra uma resposta de humor nova e a mesma avaliação semanal. Como conferir, na análise, que a atleta respondeu uma única vez ao questionário semanal?

No DRIFT by MINDS, cada sessão agendada tem sua Configuração Funcional Diária Intraindivíduo (CFD-I). Ela situa o relato atual no histórico da própria atleta. Reúne a BRUMS por sessão, as 12 subescalas de estresse e recuperação do RESTQ-Sport-36 e seu balanço derivado por semana, o coping (ACSI-28BR), a autoeficácia geral (GSE-10) e o clima motivacional percebido (PMCSQ-2BR) a cada 13 semanas, e a percepção do comportamento do treinador (CBSS) a cada 26 semanas. Os quatro últimos têm também aplicação na entrada.

Este exercício verifica o vínculo das respostas às sessões, a reutilização das medidas vigentes e a contagem de aplicações distintas. O arquivo de entrada fornece os horários, a elegibilidade e um balanço semanal fictício já calculado. A verificação não pontua questionários nem gera alertas.

## English

On Monday, one fictional athlete trains at 8 a.m. and 4 p.m. She completes the BRUMS before each session. The same weekly RESTQ-Sport-36 assessment is still current at both times. The afternoon session therefore has a new mood report and the same weekly assessment. How can an analyst check that the athlete completed the weekly questionnaire only once?

In DRIFT by MINDS, each scheduled session has its own within-athlete functional configuration (CFD-I in Portuguese). It places the athlete's current responses in the context of her own history. BRUMS is collected before each session. The 12 RESTQ-Sport-36 stress and recovery subscales and their derived balance are assessed weekly. Coping (ACSI-28BR), general self-efficacy (GSE-10) and perceived motivational climate (PMCSQ-2BR) are assessed at entry and every 13 weeks. Perceived coaching behaviour (CBSS) is assessed at entry and every 26 weeks.

This exercise checks which response belongs to each session, when an earlier response remains current and how many distinct responses were used. The input supplies timestamps, eligibility and one synthetic, precomputed weekly balance. Questionnaire scoring and alerts are outside the exercise.

## Executar / Run

Baixe os três arquivos abaixo para a mesma pasta. Com Python 3.8 ou posterior, execute o comando nessa pasta. / Download these three files into the same folder. With Python 3.8 or later, run the command there. No packages are required.

- [Script](verify_session_context.py)
- [Entradas / Inputs](session_context_inputs.json)
- [Saídas esperadas / Expected outputs](session_context_expected.json)

```sh
python verify_session_context.py
```

| Sessão / Session | BRUMS | RESTQ-Sport-36 | Balanço / Balance |
| --- | --- | --- | --- |
| Segunda, 8h / Monday 8 a.m. | B1 | R1 | 0 |
| Segunda, 16h / Monday 4 p.m. | B2 | R1 | 0 |
| Quarta, 8h30 / Wednesday 8:30 a.m. | B3 | Vencido / Expired | `null` |

Na terça-feira, sem treino agendado, são esperadas zero sessões e zero faltas de BRUMS. No período inteiro, a ordem BRUMS, RESTQ-Sport-36, ACSI-28BR, GSE-10, PMCSQ-2BR e CBSS deve produzir **3, 1, 1, 1, 1, 1** aplicações distintas utilizadas. No arquivo JSON, o zero de segunda é um valor observado. Na quarta, `null` registra que a janela seguinte fechou sem resposta elegível.

Tuesday is a day off, with zero scheduled sessions and zero missing BRUMS responses. Across the exercise, the expected counts of distinct responses used are **3, 1, 1, 1, 1, 1**, in the instrument order above. Monday's zero is an observed value. Wednesday's `null` records that the next collection window closed without an eligible response.

**Devolutiva / Feedback.** No [convite público](https://github.com/freddyvelloso-ship-it/pingo-brums-simulation/issues/1), informe a versão do Python, a contagem e qualquer divergência. Em que situação suas rotinas contariam R1 duas vezes? / In the [public invitation](https://github.com/freddyvelloso-ship-it/pingo-brums-simulation/issues/1), please report your Python version, the counts and any discrepancy. Under what circumstances would your analysis count R1 twice?
