import customtkinter as ctk
from tkinter import filedialog, messagebox
import pandas as pd
import numpy as np
import warnings
from datetime import datetime
import os

warnings.filterwarnings('ignore')

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

def padronizar_cpf(serie_cpf):
    s = serie_cpf.astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    s = s.str.replace(r'\D', '', regex=True)
    s = s.replace('', np.nan)
    s = s.apply(lambda x: str(x).zfill(11) if pd.notna(x) and str(x).lower() != 'nan' else np.nan)
    s = s.apply(lambda x: f"{x[:3]}.{x[3:6]}.{x[6:9]}-{x[9:]}" if pd.notna(x) else x)
    return s

class AppILPI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Sistema de Monitoramento Epidemiológico - Vigilância")
        self.geometry("600x450")
        self.resizable(False, False)
        
        self.arquivos_selecionados = []

        self.label_titulo = ctk.CTkLabel(self, text="Consolidador de Relatórios (ILPI)", font=ctk.CTkFont(size=20, weight="bold"))
        self.label_titulo.pack(pady=(20, 10))

        self.label_instrucao = ctk.CTkLabel(self, text="1. Selecione os relatórios mensais no formato CSV.", font=ctk.CTkFont(size=14))
        self.label_instrucao.pack()

        self.btn_selecionar = ctk.CTkButton(self, text="📁 Selecionar Planilhas", command=self.selecionar_arquivos, width=200, height=40)
        self.btn_selecionar.pack(pady=15)

        self.textbox_arquivos = ctk.CTkTextbox(self, width=500, height=120, state="disabled")
        self.textbox_arquivos.pack(pady=5)

        self.btn_processar = ctk.CTkButton(self, text="⚙️ Processar e Salvar Consolidado", command=self.processar, width=250, height=45, fg_color="#107C41", hover_color="#0A532B")
        self.btn_processar.pack(pady=20)
        self.btn_processar.configure(state="disabled")

    def selecionar_arquivos(self):
        arquivos = filedialog.askopenfilenames(
            title="Selecione as planilhas CSV",
            filetypes=[("Arquivos CSV", "*.csv")]
        )
        if arquivos:
            self.arquivos_selecionados = list(arquivos)
            self.textbox_arquivos.configure(state="normal")
            self.textbox_arquivos.delete("1.0", "end")
            for arq in self.arquivos_selecionados:
                self.textbox_arquivos.insert("end", f"📄 {os.path.basename(arq)}\n")
            self.textbox_arquivos.configure(state="disabled")
            self.btn_processar.configure(state="normal")

    def processar(self):
        local_salvar = filedialog.asksaveasfilename(
            title="Salvar Consolidado como",
            defaultextension=".csv",
            initialfile=f"Consolidado_Epidemiologico_{datetime.today().strftime('%d-%m-%Y')}.csv",
            filetypes=[("Arquivos CSV", "*.csv")]
        )
        
        if not local_salvar:
            return

        try:
            colunas_finais = [
                'Nº', 'ILPI', 'Responsável', 'DATA', 'N° RESIDENTES', 'NOME', 'CPF',
                'DATA ATUAL', 'DATA DE NASCIMENTO', 'SEXO', 'IDADE','GRAU DE DEPENDENCIA', 'CADASTRO NA UBS',
                'DATA IVCF', 'ANO IVCF', 'VALOR IVCF20', 'ACAMADO', 'ÚLCERA PRESSÃO', 'DIARREIA', 'DESIDRATAÇÃO',
                'DESNUTRIÇÃO', 'ESCABIOSE', 'HAS', 'DM', 'DRC', 'DRC(OUTROS)', 'NEOPLASIA', 'NEOPLASIA(OUTROS)',
                'NEUROLOGICA', 'NEUROLOGICA(OUTROS)', 'TRANSTORNOS MENTAIS', 'TRANSTORNOS MENTAIS(OUTROS)',
                'SINTOMA RESPIRATÓRIO', 'COVID 19', 
                'EVENTO SENTINELA', 'TIPO DE EVENTO SENTINELA', 'OBSERVAÇÃO SENTINELA', 
                'QUEDA', 'DATA DA QUEDA', 'HORA DA QUEDA', 'LOCAL DA QUEDA',
                'TIPO DE QUEDA', 'MECANISMO DA QUEDA', 'QUEDA COM LESÃO', 'TIPO LESÃO', 'INTERNAÇÃO','CAUSA DA INTERNAÇÃO',
                'LOCAL DA INTERNAÇÃO', 'DATA DA INTERNAÇÃO','DATA DA ALTA DA INTERNAÇÃO', 'DIAS DE INTERNAÇÃO',
                'ÓBITO', 'DATA ÓBITO', 'CAUSA DA MORTE', 'LOCAL DO ÓBITO', 'FICOU INTERNADO'
            ]

            tabelas_limpas = []

            for arquivo in self.arquivos_selecionados:
                try:
                    df_bruto = pd.read_csv(arquivo, sep=';', encoding='latin1', header=None)
                except:
                    df_bruto = pd.read_csv(arquivo, sep=',', encoding='utf-8', header=None)

                try:
                    idx_quedas = df_bruto[df_bruto.iloc[:, 0].astype(str).str.contains('RELATÓRIO DE QUEDAS', case=False, na=False)].index[0]
                    idx_outras_int = df_bruto[df_bruto.iloc[:, 0].astype(str).str.contains('INTERNAÇÃO.*EXCETO POR QUEDA', case=False, na=False)].index[0]
                    idx_ident_mortalidade = df_bruto[(df_bruto.iloc[:, 0].astype(str).str.contains('IDENTIFICAÇÃO', case=False, na=False)) & (df_bruto.index > idx_outras_int)].index[0]
                    idx_obs = df_bruto[(df_bruto.iloc[:, 0].astype(str).str.contains('OBSERVAÇÕES', case=False, na=False)) & (df_bruto.index > idx_ident_mortalidade)].index[0]
                    
                    lista_sentinela = df_bruto[df_bruto.iloc[:, 0].astype(str).str.contains('EVENTO SENTINELA', case=False, na=False)].index
                    lista_morbidade = df_bruto[df_bruto.iloc[:, 0].astype(str).str.contains('QUADRO DE MORBIDADE', case=False, na=False)].index
                    idx_sentinela = lista_sentinela[0] if len(lista_sentinela) > 0 else None
                    idx_morbidade = lista_morbidade[0] if len(lista_morbidade) > 0 else None
                except IndexError:
                    continue 

                ilpi = df_bruto.iloc[2, 1] if pd.notna(df_bruto.iloc[2, 1]) else df_bruto.iloc[2, 2]
                responsavel = df_bruto.iloc[3, 1] if pd.notna(df_bruto.iloc[3, 1]) else df_bruto.iloc[3, 2]
                mes = df_bruto.iloc[4, 1] if pd.notna(df_bruto.iloc[4, 1]) else df_bruto.iloc[4, 2]
                n_res = df_bruto.iloc[6, 0]

                df_final = pd.DataFrame(columns=colunas_finais)

                df_pac = df_bruto.iloc[16:idx_quedas].copy()
                df_pac['CPF_LIMPO'] = padronizar_cpf(df_pac.iloc[:, 2])
                df_pac = df_pac.dropna(subset=['CPF_LIMPO']) 
                df_pac = df_pac.reset_index(drop=True)

                df_final['NOME'] = df_pac.iloc[:, 0]
                df_final['SEXO'] = df_pac.iloc[:, 1]
                df_final['CPF'] = df_pac['CPF_LIMPO']
                df_final['DATA DE NASCIMENTO'] = df_pac.iloc[:, 3]
                df_final['GRAU DE DEPENDENCIA'] = df_pac.iloc[:, 4]
                df_final['IDADE'] = df_pac.iloc[:, 5]
                df_final['CADASTRO NA UBS'] = df_pac.iloc[:, 6]
                df_final['DATA IVCF'] = df_pac.iloc[:, 7]
                df_final['ANO IVCF'] = pd.to_datetime(df_final['DATA IVCF'], dayfirst=True, errors='coerce').dt.strftime('%Y')
                df_final['VALOR IVCF20'] = df_pac.iloc[:, 8]
                df_final['ACAMADO'] = df_pac.iloc[:, 9]
                df_final['ÚLCERA PRESSÃO'] = df_pac.iloc[:, 10]
                df_final['DIARREIA'] = df_pac.iloc[:, 12]
                df_final['DESIDRATAÇÃO'] = df_pac.iloc[:, 13]
                df_final['DESNUTRIÇÃO'] = df_pac.iloc[:, 14]
                df_final['ESCABIOSE'] = df_pac.iloc[:, 15]
                df_final['HAS'] = df_pac.iloc[:, 16]
                df_final['DM'] = df_pac.iloc[:, 17]
                df_final['DRC'] = df_pac.iloc[:, 18]
                df_final['DRC(OUTROS)'] = df_pac.iloc[:, 19]
                df_final['NEOPLASIA'] = df_pac.iloc[:, 20]
                df_final['NEOPLASIA(OUTROS)'] = df_pac.iloc[:, 21]
                df_final['NEUROLOGICA'] = df_pac.iloc[:, 22]
                df_final['NEUROLOGICA(OUTROS)'] = df_pac.iloc[:, 23]
                df_final['TRANSTORNOS MENTAIS'] = df_pac.iloc[:, 24]
                df_final['TRANSTORNOS MENTAIS(OUTROS)'] = df_pac.iloc[:, 25]
                df_final['SINTOMA RESPIRATÓRIO'] = df_pac.iloc[:, 26]
                df_final['COVID 19'] = df_pac.iloc[:, 27]

                dados_sentinela = pd.DataFrame()
                if idx_sentinela is not None and idx_morbidade is not None:
                    df_sent = df_bruto.iloc[idx_sentinela+2 : idx_morbidade].copy()
                    df_sent['CPF'] = padronizar_cpf(df_sent.iloc[:, 0])
                    df_sent = df_sent.dropna(subset=['CPF'])
                    
                    if not df_sent.empty:
                        dados_sentinela['CPF'] = df_sent['CPF']
                        queda = df_sent.iloc[:, 10:14].bfill(axis=1).iloc[:, 0].astype(str).str.upper()
                        suicidio = df_sent.iloc[:, 14:17].bfill(axis=1).iloc[:, 0].astype(str).str.upper()
                        violencia = df_sent.iloc[:, 17:21].bfill(axis=1).iloc[:, 0].astype(str).str.upper()
                        obs = df_sent.iloc[:, 21:29].bfill(axis=1).iloc[:, 0]
                        
                        tipos_eventos = []
                        for q, s, v in zip(queda.str.contains('X'), suicidio.str.contains('X'), violencia.str.contains('X')):
                            eventos_linha = []
                            if q: eventos_linha.append('Queda com Lesão')
                            if s: eventos_linha.append('Tentativa de Suicídio')
                            if v: eventos_linha.append('Violência Sexual')
                            tipos_eventos.append(' / '.join(eventos_linha) if eventos_linha else np.nan)
                            
                        dados_sentinela['TIPO DE EVENTO SENTINELA'] = tipos_eventos
                        dados_sentinela['OBSERVAÇÃO SENTINELA'] = obs.replace(r'^\s*|nan', np.nan, regex=True)
                        dados_sentinela = dados_sentinela.dropna(subset=['TIPO DE EVENTO SENTINELA'])
                        dados_sentinela['EVENTO SENTINELA'] = 'SIM'

                df_quedas = df_bruto.iloc[idx_quedas+2 : idx_outras_int].copy()
                df_quedas['CPF'] = padronizar_cpf(df_quedas.iloc[:, 0])
                df_quedas = df_quedas.dropna(subset=['CPF'])

                dados_quedas = df_quedas.iloc[:, [0, 5, 6, 7, 10, 13, 17, 18]].copy()
                dados_quedas.columns = ['CPF_Bruto', 'DATA DA QUEDA', 'HORA DA QUEDA', 'LOCAL DA QUEDA', 'TIPO DE QUEDA', 'MECANISMO DA QUEDA', 'QUEDA COM LESÃO', 'TIPO LESÃO']
                dados_quedas['CPF'] = df_quedas['CPF']
                dados_quedas = dados_quedas.drop(columns=['CPF_Bruto'])
                dados_quedas['QUEDA'] = 'SIM'

                int_quedas = df_quedas[df_quedas.iloc[:, 20].astype(str).str.contains('SIM', case=False, na=False)]
                int_quedas = int_quedas.iloc[:, [0, 21, 23, 24, 25]].copy()
                int_quedas.columns = ['CPF_Bruto', 'LOCAL DA INTERNAÇÃO', 'DATA DA INTERNAÇÃO', 'DATA DA ALTA DA INTERNAÇÃO', 'DIAS DE INTERNAÇÃO']
                int_quedas['CPF'] = df_quedas.loc[int_quedas.index, 'CPF']
                int_quedas = int_quedas.drop(columns=['CPF_Bruto'])
                int_quedas['CAUSA DA INTERNAÇÃO'] = 'Queda'

                df_exceto = df_bruto.iloc[idx_outras_int+2 : idx_ident_mortalidade].copy()
                df_exceto['CPF'] = padronizar_cpf(df_exceto.iloc[:, 0])
                df_exceto = df_exceto.dropna(subset=['CPF'])

                int_exceto = df_exceto.iloc[:, [0, 6, 12, 15, 18, 21]].copy()
                int_exceto.columns = ['CPF_Bruto', 'CAUSA DA INTERNAÇÃO', 'LOCAL DA INTERNAÇÃO', 'DATA DA INTERNAÇÃO', 'DATA DA ALTA DA INTERNAÇÃO', 'DIAS DE INTERNAÇÃO']
                int_exceto['CPF'] = df_exceto['CPF']
                int_exceto = int_exceto.drop(columns=['CPF_Bruto'])

                df_internacoes_unidas = pd.concat([int_exceto, int_quedas]).drop_duplicates(subset=['CPF'], keep='first')
                df_internacoes_unidas['INTERNAÇÃO'] = 'SIM'
                df_internacoes_unidas['FICOU INTERNADO'] = 'SIM'

                df_obitos = df_bruto.iloc[idx_ident_mortalidade+2 : idx_obs].copy()
                df_obitos['CPF'] = padronizar_cpf(df_obitos.iloc[:, 0])
                df_obitos = df_obitos.dropna(subset=['CPF'])

                dados_obitos = df_obitos.iloc[:, [0, 9, 11, 15, 22]].copy()
                dados_obitos.columns = ['CPF_Bruto', 'DATA ÓBITO', 'CAUSA DA MORTE', 'LOCAL DO ÓBITO', 'FICOU INTERNADO']
                dados_obitos['CPF'] = df_obitos['CPF']
                dados_obitos = dados_obitos.drop(columns=['CPF_Bruto'])
                
                dados_obitos['LOCAL DO ÓBITO'] = dados_obitos['LOCAL DO ÓBITO'].replace(r'^\s*$', np.nan, regex=True).astype(str).str.strip()
                dados_obitos['LOCAL DO ÓBITO'] = dados_obitos['LOCAL DO ÓBITO'].replace('nan', np.nan)
                dados_obitos['ÓBITO'] = 'SIM'

                df_final['CPF'] = padronizar_cpf(df_final['CPF'])
                df_final = df_final.drop_duplicates(subset=['CPF'], keep='first')
                df_final.set_index('CPF', inplace=True)
                
                if not dados_sentinela.empty:
                    dados_sentinela = dados_sentinela.drop_duplicates(subset=['CPF'], keep='first')
                    dados_sentinela.set_index('CPF', inplace=True)
                    df_final.update(dados_sentinela)

                if not dados_quedas.empty:
                    dados_quedas = dados_quedas.drop_duplicates(subset=['CPF'], keep='first')
                    dados_quedas.set_index('CPF', inplace=True)
                    df_final.update(dados_quedas)

                if not df_internacoes_unidas.empty:
                    df_internacoes_unidas.set_index('CPF', inplace=True)
                    df_final.update(df_internacoes_unidas)

                if not dados_obitos.empty:
                    dados_obitos = dados_obitos.drop_duplicates(subset=['CPF'], keep='first')
                    dados_obitos.set_index('CPF', inplace=True)
                    df_final.update(dados_obitos)

                df_final.reset_index(inplace=True)
                
                df_final['EVENTO SENTINELA'] = df_final['EVENTO SENTINELA'].fillna('NÃO')
                df_final['INTERNAÇÃO'] = df_final['INTERNAÇÃO'].fillna('NÃO')
                df_final['FICOU INTERNADO'] = df_final['FICOU INTERNADO'].fillna('NÃO')
                df_final['ÓBITO'] = df_final['ÓBITO'].fillna('NÃO')

                df_final['ILPI'] = ilpi
                df_final['Responsável'] = responsavel
                df_final['DATA'] = mes
                df_final['N° RESIDENTES'] = n_res
                df_final['DATA ATUAL'] = datetime.today().strftime('%d/%m/%Y')

                tabelas_limpas.append(df_final)

            if tabelas_limpas:
                mestre = pd.concat(tabelas_limpas, ignore_index=True)
                mestre['Nº'] = range(1, len(mestre) + 1)
                mestre = mestre.fillna("")
                mestre.to_csv(local_salvar, index=False, sep=';', encoding='latin1')
                
                messagebox.showinfo("Sucesso!", f"Processamento concluído com sucesso!\n\nForam processados {len(mestre)} pacientes.")
                
                self.arquivos_selecionados = []
                self.textbox_arquivos.configure(state="normal")
                self.textbox_arquivos.delete("1.0", "end")
                self.textbox_arquivos.configure(state="disabled")
                self.btn_processar.configure(state="disabled")

            else:
                messagebox.showwarning("Aviso", "Nenhuma tabela pôde ser processada. Verifique as planilhas selecionadas.")

        except Exception as e:
            messagebox.showerror("Erro de Processamento", f"Ocorreu um erro:\n{str(e)}")


if __name__ == "__main__":
    app = AppILPI()
    app.mainloop()