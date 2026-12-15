import type React from 'react';
import type {PropsPeca} from './base';
import {Carimbo, CartelaFrase, Encerramento, Vinheta} from './Cenas';
import {PalavraGigante} from './PalavraGigante';
import {TelaDividida} from './TelaDividida';

// Peças prontas do modelo /editar-video (atualizadas junto com o plugin — não edite aqui;
// para mudar uma peça só para um cliente, copie para <cliente>/marca/efeitos/ com o mesmo nome: efeitos do cliente têm prioridade).
// Uso: {"tipo": "custom", "componente": "<Nome>", ...} no edicao.json. Props documentadas no topo de cada peça.
export const pecas: Record<string, React.FC<PropsPeca>> = {
  PalavraGigante,
  TelaDividida,
  Carimbo,
  CartelaFrase,
  Encerramento,
  Vinheta,
};
