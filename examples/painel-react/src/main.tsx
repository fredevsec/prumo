import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { prazo } from './api'
import { criarApi, type Cenario } from './apiFicticia'
import { App } from './App'
import { registrar } from './registro'
import './painel.css'

const cenarios: readonly Cenario[] = ['normal', 'vazio', 'erro', 'carregando', 'recusa']
const pedido = new URLSearchParams(location.search).get('estado')
const raiz = document.getElementById('raiz')
if (!raiz) throw new Error('Falta o elemento #raiz no HTML')

const api = criarApi(cenarios.find((c) => c === pedido))

createRoot(raiz, { onCaughtError: registrar, onUncaughtError: registrar }).render(
  <StrictMode>
    <App api={api} primeira={api.listar(prazo())} />
  </StrictMode>,
)
