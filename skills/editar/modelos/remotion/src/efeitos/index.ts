import type React from 'react';
import type {Elemento, Marca} from '../tipos';

// Efeitos personalizados criados na fase 5 (um arquivo por efeito nesta pasta).
// Registre aqui com o nome usado em edicao.json -> {"tipo": "custom", "componente": "NomeDoEfeito"}.
// Todo efeito recebe a marca: use marca.cores / fontes, nunca cores fixas.
export type PropsEfeito = {elemento: Elemento; marca: Marca; duracaoFrames: number} & Record<string, unknown>;

export const efeitos: Record<string, React.FC<PropsEfeito>> = {
  // Exemplo: GlitchTexto: GlitchTexto,
};
