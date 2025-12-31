
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import canmatrix
import canmatrix.formats
import canmatrix.formats.dbc
from canmatrix import Signal
import pandas as pd
import os
import logging
import copy 
import numpy as np
from datetime import datetime
#for MSG duplication
#rev6- pulizia e ottimizzazione
"""
np to string np.array_str()
"""

class CanMatrixApp(tk.Tk):
    def __init__(self):
        """
        CLASS for __init__
        
        :param self: Description
        global class parameter for 
        - TK inteface
        - Dataframe for csv management
        - list for listbox management
        """
        super().__init__()
        self.title("CAN Matrix Manager")
        self.geometry("1200x1000")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True)
        
        #define db for canmatrix
        self.db = None
        self.dbnew = None
        self.dbsnew = None
        
        #define dataframe
        #self.SGNdata= None
        self.SGNdata = pd.DataFrame()

        self.check_vars = []
        self.check_vars_sig = []
        self.check_loop=[]
        self.examplecsvfilename="PGN_LIST-example.csv"

        #logging
        # Example log messages
        #logging.info('This is an info message.')
        #logging.warning('This is a warning message.')
        #logging.error('This is an error message.')
        # Configure logging
        logging.basicConfig(
            filename='canmatrix.log',        # Log file name
            level=logging.INFO,        # Logging level (INFO, DEBUG, ERROR, etc.)
            format='%(asctime)s - %(levelname)s - %(message)s'
        )


        self.ecu_page = ttk.Frame(self.notebook)
        self.frame_page = ttk.Frame(self.notebook)
        self.signal_page = ttk.Frame(self.notebook)
        self.message_page = ttk.Frame(self.notebook)
        self.create_page = ttk.Frame(self.notebook)


        self.notebook.add(self.ecu_page, text='ECUs')
        self.notebook.add(self.frame_page, text='Frames')
        self.notebook.add(self.signal_page, text='Signals')
        self.notebook.add(self.message_page, text='Message MGMT')
        self.notebook.add(self.create_page, text='NEW matrix')

        self.create_menu()
        self.create_page_layout(self.ecu_page, 'ecu')
        self.create_page_layout(self.frame_page, 'frame')
        self.create_page_layout(self.signal_page, 'signal')
        self.create_messagepage_layout(self.message_page, 'message')
        self.create_newmatrix_layout(self.create_page, 'matrix')

    #Create main Menu
    def create_menu(self):
        menubar = tk.Menu(self)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Open CAN Database", command=self.load_can_db)
        filemenu.add_command(label="Save As", command=self.save_can_db)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.quit)
        menubar.add_cascade(label="File", menu=filemenu)
        self.config(menu=menubar)

    #Support refresh pages function
    def refresh_all_pages(self):
        self.refresh_list('ecu')
        self.refresh_list('frame')
        self.refresh_list('signal')
        #self.refresh_list('message')

    #Support refresh pages function
    def refresh_list(self, page_type, filtro=""):
        """
        Docstring for refresh_list
        
        :param self: self
        :param page_type: 3 tab management
        :param filtro: select TAB
        """
        listbox = getattr(self, f"{page_type}_listbox")
        listbox.delete(0, tk.END)
        if self.db:
            if page_type == 'ecu':
                for ecu in self.db.ecus:
                    if filtro.lower() in ecu.name.lower():
                        listbox.insert(tk.END, ecu.name)
            elif page_type == 'frame':
                for frame in self.db.frames:
                    label = f"{frame.name} (ID: {frame.arbitration_id.id})"
                    if filtro.lower() in label.lower():
                        listbox.insert(tk.END, label)
            elif page_type == 'signal':
                for frame in self.db.frames:
                    for signal in frame.signals:
                        label = f"{signal.name} (Frame: {frame.name})"
                        if filtro.lower() in label.lower():
                            listbox.insert(tk.END, label)
            elif page_type == 'message':
                print("agggiorn pagina message mgmt")

    #used by create_page_layout (function to create TAB windows: ECUs, Frames, Signals)
    def create_page_layout(self, page, page_type):
        """
        Docstring for create_page_layout
        
        :param self: Description
        :param page: 3 tab management
        :param page_type: TAB
        """
        frame = ttk.Frame(page)
        frame.pack(fill='both', expand=True, padx=10, pady=10)

        tk.Label(frame, text="Filtro: inserisci testo per cercare nella lista").pack(anchor='w')
        filter_entry = tk.Entry(frame)
        filter_entry.pack(fill='x', pady=5)

        tk.Label(frame, text="Elenco degli elementi disponibili").pack(anchor='w')
        listbox = tk.Listbox(frame, height=10)
        listbox.pack(fill='x', pady=5)

        if page_type == 'frame':
            listbox.bind('<Double-Button-1>', self.show_frame_details)
        
        if page_type == 'ecu':
            listbox.bind('<Double-Button-1>', self.show_ecu_details)

        tk.Label(frame, text="Campo di testo per modificare o aggiungere").pack(anchor='w')
        entry = tk.Entry(frame)
        entry.pack(fill='x', pady=5)

        def print_entry():
            print(f"[{page_type.upper()}] Entry content: {entry.get()}")

        def apply_filter():
            print(f"filter_entry.get(){type(filter_entry.get())}")
            self.refresh_list(page_type, filter_entry.get())

        def modify_selected():
            if page_type == 'ecu' and self.db:
                selection = listbox.curselection()
                if selection:
                    index = selection[0]
                    new_name = entry.get()
                    if new_name:
                        self.db.ecus[index].name = new_name
                        self.refresh_list('ecu')

        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=5)

        tk.Button(button_frame, text="Stampa contenuto", command=print_entry).pack(side='left', padx=5)
        tk.Button(button_frame, text="Modifica selezionato", command=modify_selected).pack(side='left', padx=5)
        tk.Button(button_frame, text="Filtra", command=apply_filter).pack(side='left', padx=5)

        tk.Label(frame, text="Seleziona un'opzione dal menu a discesa").pack(anchor='w')
        combobox = ttk.Combobox(frame, values=["Opzione 1", "Opzione 2", "Opzione 3"])
        combobox.pack(fill='x', pady=5)

        setattr(self, f"{page_type}_listbox", listbox)
        setattr(self, f"{page_type}_entry", entry)
        setattr(self, f"{page_type}_combobox", combobox)

    #used by create_page_layout for TAB win FRAMEs
    def show_frame_details(self, event):
        #print (f" Framename : {frame.name} - ")
        selection = self.frame_listbox.curselection()
        if selection and self.db:
            index = selection[0]
            frame = self.db.frames[index]
            print (f" Framename : {frame.name} - ")
        
            detail_win = tk.Toplevel()
            #orig detail_win.title(f"Modifica Frame: {frame.name}")
            detail_win.title(f"Modifica Frame: ")
            detail_win.geometry("700x600")

            canvas = tk.Canvas(detail_win)
            scrollbar = ttk.Scrollbar(detail_win, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)

            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(
                    scrollregion=canvas.bbox("all")
                )
            )
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Abilita lo scroll con la rotellina del mouse
            def _on_mousewheel(event):
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

            canvas.bind_all("<MouseWheel>", _on_mousewheel)  # Windows/macOS
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            def add_labeled_entry(parent, label_text, default_value):
                frame = ttk.Frame(parent)
                frame.pack(fill='x', pady=2)
                label = ttk.Label(frame, text=label_text, width=20, anchor='w')
                label.pack(side='left')
                entry = ttk.Entry(frame)
                entry.insert(0, str(default_value))
                entry.pack(side='left', fill='x', expand=True)
                return entry
            # Frame attributes
            entries = {}
            entries['name'] = add_labeled_entry(scrollable_frame, "Nome", frame.name)
            entries['id'] = add_labeled_entry(scrollable_frame, "ID", frame.arbitration_id.id)
            entries['size'] = add_labeled_entry(scrollable_frame, "Dimensione (byte)", frame.size)
            entries['transmitters'] = add_labeled_entry(scrollable_frame, "Trasmettitori", ', '.join(frame.transmitters))
            entries['comment'] = add_labeled_entry(scrollable_frame, "Commento", frame.comment or '')

            ttk.Label(scrollable_frame, text="--- Segnali ---", font=('Arial', 10, 'bold')).pack(pady=5)

            signal_entries = []
            for sig in frame.signals:
                sig_frame = ttk.LabelFrame(scrollable_frame, text=f"Segnale: {sig.name}")
                sig_frame.pack(fill='x', padx=5, pady=5)
                sig_dict = {
                    'name': add_labeled_entry(sig_frame, "Nome", sig.name),
                    'start_bit': add_labeled_entry(sig_frame, "Start bit", sig.start_bit),
                    'size': add_labeled_entry(sig_frame, "Lunghezza (bit)", sig.size),
                    'is_signed': add_labeled_entry(sig_frame, "Tipo", 'Signed' if sig.is_signed else 'Unsigned'),
                    'factor': add_labeled_entry(sig_frame, "Fattore", sig.factor),
                    'offset': add_labeled_entry(sig_frame, "Offset", sig.offset),
                    'min': add_labeled_entry(sig_frame, "Min", sig.min),
                    'max': add_labeled_entry(sig_frame, "Max", sig.max),
                    'unit': add_labeled_entry(sig_frame, "Unità", sig.unit or ''),
                    'receivers': add_labeled_entry(sig_frame, "Ricevuto da", ', '.join(sig.receivers)),
                    'comment': add_labeled_entry(sig_frame, "Commento", sig.comment or '')
                }
                signal_entries.append(sig_dict)

            def convert_value(key, value):
                if key in ["start_bit", "size"]:
                    return int(value)
                elif key in ["factor", "offset", "min", "max"]:
                    return float(value)
                elif key in ["receivers", "transmitters"]:
                    value_rx=[r.strip() for r in value.split(",") if r.strip()]
                    return value_rx #return empty for test
                elif key in ["is_signed"]:
                    #print(f"-------convertvalue_ PRIMA{key} con valore stripped e lowered : {value} ")
                    if value == "Unsigned":
                        #print(f"-------convertvalue_ DOPO{key} con valore stripped e lowered : {value} ")
                        value = False
                    return bool(value) # is_signed 
                else:
                    return value  # stringa o altro
                           
            def update_database_entry():
                print("=== Frame ===")
                print(f"frame.name {frame.name}")
                print("=== Frame ===")
                
                #update message data
                #cycle on data in the app-window 
                for key, entry in entries.items():
                    print(f"cycle over: {key}: {entry.get()}")
                    msg_name= entries["name"].get()
                    print(f"in cycle message name : {msg_name}")
                    
                    if hasattr(frame, key):
                        raw_value = entry.get()
                        print (f"in hasattr {key}raw_value {raw_value}")
                    value = convert_value(key, raw_value)
                    setattr(frame, key, value)

                #frame = self.db.frames[index]                
                
                #update signals in the message
                for i, sig_dict in enumerate(signal_entries):
                    sig_name = sig_dict["name"].get()
                    print(f"Segnale {i+1}: {sig_name}")
                    for key, entry in sig_dict.items():
                        #print(f"Segnale :{sig_dict["name"].get()} - attributo: {key} con valore: {sig_dict[key].get()}")
                        if key == "name":
                            #print (f"eccolo {entry.get()}")
                            sig_name2update =entry.get()
                            signal = next((s for s in frame.signals if s.name == sig_name2update), None)
                            #print(f"segnale   {signal}")
                            #print(f"segnale   {type(signal)}")
                        # Uso:
                        if hasattr(signal, key):
                            raw_value = entry.get()
                        #    if key == "receivers":
                            #print(f"hasattr:KEY:{key} -    {signal}. - rwa {raw_value}")
                                #value=[r.strip() for r in raw_value.split(",") if r.strip()]
                        value = convert_value(key, raw_value)
                        #print(f"Segnale scirtto :{signal} - attributo: {key} con valore convertito: {value}")
                        setattr(signal, key, value)
                        #print(f"Aggiornato {key} a {value}")
                print (f" Framename update FINOT : {frame.name} - ")

            ttk.Button(scrollable_frame, text="Salva", command=lambda: update_database_entry()).pack(pady=10)

        if selection and self.db:
            index = selection[0]
            frame = self.db.frames[index]
            print (f" Framename : {frame.name} - ")

            detail_win = tk.Toplevel(self)
            detail_win.title(f"Dettagli Frame: {frame.name}")
            detail_win.geometry("600x500")

            text = tk.Text(detail_win, wrap='word')
            text.pack(fill='both', expand=True)

            details = f"=== Dettagli Frame ==="
            details += f"Nome: {frame.name}"
            details += f"ID: {frame.arbitration_id.id}"
            details += f"Dimensione: {frame.size} byte"
            details += f"Trasmettitori: {', '.join(frame.transmitters)}"
            details += f"Commento: {frame.comment or 'Nessuno'}"
            details += f"--- Segnali ---"
            for sig in frame.signals:
                details += f"Nome: {sig.name} \n"
                details += f"  Start bit: {sig.start_bit} \n"
                details += f"  Lunghezza: {sig.size} bit\n"
                details += f"  Tipo: {'Signed' if sig.is_signed else 'Unsigned'}\n"
                details += f"  Fattore: {sig.factor}, Offset: {sig.offset}\n"
                details += f"  Min: {sig.min}, Max: {sig.max}\n"
                details += f"  Unità: {sig.unit or '-'}\n"
                details += f"  Ricevuto da: {', '.join(sig.receivers)}\n"
                details += f"  Commento: {sig.comment or '-'}\n"

            text.insert('1.0', details)
            text.config(state='disabled')

    #used by create_page_layout for TAB win ECUs
    def show_ecu_details(self, event):
        #print (f" Framename : {frame.name} - ")
        print(f"canmatrix.ecus type {type(self.db.ecus)}")
        ecu_dummy = self.db.ecus[1] #("NEM")
        #ok add new ECU self.db.ecus.append(ecu_dummy)
        
        # Access the attribute later
        source_address = ecu_dummy.attributes.get("NmStationAddress")
        print(f"source_addressbefore{source_address}")
        #print(ecu_dummy.attributes["SourceAddress"])
        # Set a custom attribute for source address
        #ecu_dummy.add_attribute("SourceAddress", "0x15")  # or use an integer like 21
        #print(f"source_address after {source_address}")
        
        
        selection = self.ecu_listbox.curselection()
        if selection and self.db:
            index = selection[0]
            ECU = self.db.ecus[index]
            ECUaLL = self.db.ecus
            print("-HOW many-")
            #print(self.db.ecus.count())
            print("----")
            self.db.ecus
            for ecu in self.db.ecus:
                print(f"ECU: {ecu.name}")
                for key, value in ecu.attributes.items():
                    print(f"key  {key}- value  {value}")
                    source_address = ecu.attributes.get("NmStationAddress")
                    print(f"ecu  {ecu.name}- source_address  {hex(int(source_address))}")
                    
            #self.db.ecus.remove('0') 
            print("-HOW many-")
            print(self.db.ecus.count(ECUaLL))
            print("----")
            
            print(f" instance.__class__.__doc__) {self.db.ecus.__class__.__doc__}")
            print(f" dir(instance)) {dir(self.db.ecus)}")
            print("--")
            print(self.db.ecus.remove.__doc__)
            print("----")
            for attr_name in dir(self.db.ecus):
                attr = getattr(self.db.ecus, attr_name)
                if callable(attr) and not attr_name.startswith("__"):
                    print(f"Method: {attr_name}")
                    print(f"Description: {attr.__doc__}\n")


            #frame = self.db.frames[index]
            #print (f" Framename : {frame.name} - ")
        
            detail_win = tk.Toplevel()
            #orig detail_win.title(f"Modifica Frame: {frame.name}")
            detail_win.title(f"Modifica ECU: {ecu.name}")
            detail_win.geometry("700x600")
            canvas = tk.Canvas(detail_win)
            scrollbar = ttk.Scrollbar(detail_win, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(
                    scrollregion=canvas.bbox("all")
                )
            )
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)            
            def add_labeled_entry(parent, label_text, default_value):
                frametk = ttk.Frame(parent)
                frametk.pack(fill='x', pady=2)
                label = ttk.Label(frametk, text=label_text, width=20, anchor='w')
                label.pack(side='left')
                entry = ttk.Entry(frametk)
                entry.insert(0, str(default_value))
                entry.pack(side='left', fill='x', expand=True)
                return entry
            # Frame attributes
            entries = {}
            entries['name'] = add_labeled_entry(scrollable_frame, "Nome", ecu.name)
            #entries['id'] = add_labeled_entry(scrollable_frame, "SA", ecu.NmStationAddress)
            ttk.Label(scrollable_frame, text="--- Segnali ---", font=('Arial', 10, 'bold')).pack(pady=5)

    #create layout for message only - TAB win "Message MGMT"
    def create_messagepage_layout(self, page, page_type):
        frame = ttk.Frame(page)
        frame.pack(fill='both', expand=True, padx=10, pady=10)
        def clean_entry():
            for i in self.tree.get_children():
                self.tree.delete(i)
            self.refresh_list('message')
            #print(f"[{page_type.upper()}] Entry content: {entry.get()}")

        def apply_filter():
            self.refresh_list(page_type, filter_entry.get())

        def modify_selected():
            if page_type == 'ecu' and self.db:
                selection = listbox.curselection()
                if selection:
                    index = selection[0]
                    new_name = entry.get()
                    if new_name:
                        self.db.ecus[index].name = new_name
                        self.refresh_list('ecu')

        #first 2 text and botton
        first_frame = ttk.Frame(frame)
        first_frame.pack(pady=5,anchor='w')
        #label di esempio
        tk.Label(first_frame, text="prova prova").pack(side=tk.LEFT,anchor='w')
        filter_entry = tk.Entry(first_frame,width=15)
        filter_entry.pack(side=tk.LEFT,expand=False, padx=5)
        tk.Button(first_frame, text="ECUs", command=clean_entry).pack(side='left', padx=5)
        #tk.Label(first_frame, text="campo di test").pack(side=tk.BOTTOM , fill=tk.X )
        #filter_entry2 = tk.Entry(first_frame,width=15)
        #filter_entry2.pack(side=tk.LEFT,expand=True, padx=5)

        #ORizzontal button block
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=5)
        tk.Button(button_frame, text="Message mgmt Stampa", command=clean_entry).pack(side='left', padx=5)
        tk.Button(button_frame, text="Modifica selezionato", command=modify_selected).pack(side='left', padx=5)
        tk.Button(button_frame, text="Filtra", command=apply_filter).pack(side='left', padx=5)

        #management message: filter loaded messages
        filter_frame = tk.Frame(page)
        filter_frame.pack(pady=5)
        tk.Label(filter_frame, text="Filter Column:").pack(side=tk.LEFT)
        self.filter_column = tk.Entry(filter_frame, width=15)
        self.filter_column.pack(side=tk.LEFT, padx=5)
        tk.Label(filter_frame, text="Value:").pack(side=tk.LEFT)
        self.filter_value = tk.Entry(filter_frame, width=20)
        self.filter_value.pack(side=tk.LEFT, padx=5)
        filter_button = tk.Button(filter_frame, text="Apply Filter", command=self.apply_filter)
        filter_button.pack(side=tk.LEFT, padx=5)


        # final Button block 
        #Button to list of messages as csv file 
        open_button = tk.Button(page, text="Open CSV File", command=self.open_message_csv)
        open_button.pack(pady=5)

        # Button to print selected rows
        print_button = tk.Button(page, text="Print Selected Rows", command=self.print_selected_rows)
        print_button.pack(pady=5)

        # Button to add in pandas DF tle list of messages - name it DF_MSG
        df_msg_button = tk.Button(page, text="Insert in dataframe", command=self.insert_selected_msg)
        df_msg_button.pack(pady=6)

        # view list of messages
        # Scrollbar
        scrollbar = ttk.Scrollbar(frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        # Treeview
        self.tree = ttk.Treeview(frame, yscrollcommand=scrollbar.set, selectmode="extended")
        self.tree.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree.yview)

    #create layout for TAB win "New Matrix" Windows
    def create_newmatrix_layout(self, page, page_type):
        def ecu_from_dbc():
            #print(f"newECUname_text.get(){type(newECUname_text)}")
            self.refresh_MSGlist_newmatrix_double()
        
        def add_new_ecu_in_dbc():
            #print(f"newECUname_text.get(){type(newECUname_text)}")
            self.add_new_ecu_in_dbc_ext(self.newECUname_text.get(), self.newECUsourceaddress_text.get(),self.newECUcomm_text2.get())
        
        def remove_ecu_dbc():
            #print(f"newECUname_text.get(){type(newECUname_text)}")
            selectionRemECU = self.listboxECU.curselection()
            value = self.listboxECU.get(selectionRemECU[0])

            print(f"remove_ecu_dbc int value {value}")
            if selectionRemECU and self.dbnew:
                self.remove_ecu_dbc_ext(value)

        def dummyfunction_int():
            print(f"internal dummy function")
            self.dummyfunction()
        def update_message_list():
            #print(f"newECUname_text.get(){type(newECUname_text)}") #  refresh_MSGlist_newmatrix_f(self, filtro=""):
            selectedECU = self.listboxECU.curselection()
            print (f"selectedECU: {selectedECU}")
            if selectedECU and self.dbnew:
                value = self.listboxECU.get(selectedECU[0])
                print (f"value: {value}")
                self.refresh_MSGlist_newmatrix_f(selectedECU)
        
        def on_key(event):
            print("Typed:")
            CANID_textbox_int=int(self.MSGSA_text.get())
            CANID_hex_str= f"0x{CANID_textbox_int:X}"
            self.MSGESA_read_label.config(text=CANID_hex_str)

        #PAGE container of grid. in any grid add a frame with the element
        container_newmatrix = ttk.Frame(page)
        container_newmatrix.pack(fill="both", expand=True, padx=10, pady=10)
        """for i in range(3):
            container_newmatrix.grid_rowconfigure(i, weight=1)
            container_newmatrix.grid_columnconfigure(i, weight=1)
        """
        """
          ====== ROW1 file management
        """
        # ----- ROW0 file management
        #frames in row 1 [0] of the grid [action botton]
        #in row 1 of grid start new project with empty dbc [botton open new empty dbc]
        #info
        row0_height=0
        frameNEW1 = tk.Frame(container_newmatrix, height=50, width=50, bg=f"#000000")
        frameNEW1.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")
        label0_frame0=tk.Label(frameNEW1, text="Manage .dbc file/project" , wraplength=200,).place( relwidth=1, relheight=1)
        frameNEW1.config(height=row0_height)  # fixed height
        frameNEW1.grid_propagate(False)
        #open new empty dbc
        frameNEW2 = tk.Frame(container_newmatrix, height=5,  bg=f"#000000")
        frameNEW2.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
        newdbc= tk.Button(frameNEW2, text="Open NEW dbc", command=self.open_new_dbc).place( relwidth=1, relheight=1)
        #frameNEW2.config(height=row0_height)  # fixed height
        #frameNEW2.grid_propagate(False)

        #save new dbc
        frameNEW3 = tk.Frame(container_newmatrix, height=50,  bg=f"#000000")
        frameNEW3.grid(row=0, column=2, padx=5, pady=5, sticky="nsew")
        newdbc2= tk.Button(frameNEW3, text="SAVE NEW dbc", command=self.save_new_dbc).place( relwidth=1, relheight=1)
        frameNEW3.config(height=row0_height)  # fixed height
        frameNEW3.grid_propagate(False)
        """#working on dbc file
        frameNEW4 = tk.Frame(container_newmatrix,  bg=f"#e0e0e1")
        frameNEW4.grid(row=0, column=3, padx=5, pady=5, sticky="nsew")
        self.DBCopen_label = tk.Label(frameNEW4, text="NO dbc open")
        self.DBCopen_label.pack(fill='x', side='left')
        """

        """
          ====== ROW2 ECU element management
        """
        #frames in row 2 [1] of the grid [name][list box of element][action botton]
        #in row 2 of grid ECU elements
        #name
        frameECU1 = tk.Frame(container_newmatrix, width=100, bg=f"#e0e0e1")
        frameECU1.grid(row=1, column=0, rowspan=3, padx=5, pady=5, sticky="nsew")
        #label_frame1=tk.Label(frameECU1, text="ECU").pack(fill='x')
        label_frame1=tk.Label(frameECU1, text="ECU" , font=("Arial", 14)).place( relwidth=1, relheight=1)
        #ecu list box
        frameECU2 = tk.Frame(container_newmatrix,  bg=f"#e0e0e1")
        frameECU2.grid(row=1, column=1,rowspan=3, padx=5, pady=5, sticky="nsew")
        self.listboxECU = tk.Listbox(frameECU2, height=10)
        self.listboxECU.pack(fill='x', pady=5,expand=True)
        #self.listboxECU.bind('<Double-Button-1>',  lambda event: update_message_list)
        self.listboxECU.bind('<Double-Button-1>', self.refresh_MSGlist_newmatrix_double)
        #self.listboxECU.bind('<Double-Button-1>',  update_message_list)
        #ECU col2
        #ECU 
        frameECU3a = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameECU3a.grid(row=1, column=2,  padx=5, pady=5, sticky="nsew")
        ECUname_label = tk.Label(frameECU3a, text="ECU name").pack(fill='x')
        self.ECUname_text = tk.Entry(frameECU3a)
        self.ECUname_text.pack(fill='x')
        ECUname_label = tk.Label(frameECU3a, text="ECU SA[int]").pack(fill='x')
        self.ECUsourceaddress_text = tk.Entry(frameECU3a)
        self.ECUsourceaddress_text.pack(fill='x')
        ECUcomm_label2 = tk.Label(frameECU3a, text="ECU comment").pack(fill='x')
        self.ECUcomm_text2 = tk.Entry(frameECU3a)
        self.ECUcomm_text2.pack(fill='x')
       #read ECU list from csv
        frameECU3c = tk.Frame(container_newmatrix,  bg=f"#e0e0e1")
        frameECU3c.grid(row=2, column=2, padx=5, pady=5, sticky="nsew")
        botton_dbc= tk.Button(frameECU3c, text="show all MSG", command=self.refresh_MSGlist_newmatrix_f).pack(fill='x', padx=5)
                #remove selected  ECU
        frameECU3e = tk.Frame(container_newmatrix,  bg=f"#e0e0e1")
        frameECU3e.grid(row=3, column=2, padx=5, pady=5, sticky="nsew")
        tk.Label(frameECU3e, text="Select the ECU to be removed").pack(fill='x')
        newECUname_text3 = tk.Entry(frameECU3e)
        newECUname_text3.pack(fill='x')
        #ECU col3
        frameECU3b = tk.Frame(container_newmatrix,  bg=f"#e0e0e1")
        frameECU3b.grid(row=1, column=3, padx=5, pady=5, sticky="nsew")
        newECUname_label = tk.Label(frameECU3b, text="new ECU name (case sensitive)").pack(fill='x')
        self.newECUname_text = tk.Entry(frameECU3b)
        self.newECUname_text.pack(fill='x')
        newECUname_label = tk.Label(frameECU3b, text="new ECU SA[int]").pack(fill='x')
        self.newECUsourceaddress_text = tk.Entry(frameECU3b)
        self.newECUsourceaddress_text.pack(fill='x')
        newECUcomm_label2 = tk.Label(frameECU3b, text="new ECU comment").pack(fill='x')
        self.newECUcomm_text2 = tk.Entry(frameECU3b)
        self.newECUcomm_text2.pack(fill='x')
        botton_dbc= tk.Button(frameECU3b, text="ADD NEW ECU", command=add_new_ecu_in_dbc).pack(fill='x', padx=5,)
        #botton_dbc= tk.Button(frameECU3b, text="ADD NEW ECU", command=add_new_ecu_in_dbc).place( relwidth=1, relheight=1)
     
        frameECU3d = tk.Frame(container_newmatrix, bg=f"#e0e0e1")
        frameECU3d.grid(row=2, column=3, padx=5, pady=5, sticky="nsew")
        botton_dbc= tk.Button(frameECU3d, text="remove ECU - selected in the list", command=remove_ecu_dbc).pack(fill='x', padx=5)

        frameECU3f = tk.Frame(container_newmatrix,  bg=f"#e0e0e1")
        frameECU3f.grid(row=3, column=3, padx=5, pady=5, sticky="ns")
        botton_dbc= tk.Button(frameECU3f, text="NOT impl", command=dummyfunction_int).pack(fill='x', padx=5)


        """
          ====== ROW3 Message elements management
        """
        #frames in row 3 [grid row 2][name][list box of element][action botton]
        #title - MSG
        frameMSG1 = tk.Frame(container_newmatrix, width=100, bg=f"#e0e0e1")
        frameMSG1.grid(row=4, column=0, rowspan=6, padx=5, pady=5, sticky="nsew")
        label_frame2=tk.Label(frameMSG1, text="MSG", font=("Arial", 14)).place( relwidth=1, relheight=1)
        
        #message list box
        frameMSG2 = tk.Frame(container_newmatrix,  bg=f"#e0e0e1")
        frameMSG2.grid(row=4, column=1,rowspan=7, padx=5, pady=5, sticky="nsew")
        self.listboxMSG = tk.Listbox(frameMSG2, height=10)
        self.listboxMSG.pack(fill='x', pady=5,expand=True)
        self.listboxMSG.bind('<Button-1>', self.refresh_MSGtextbox_single)
        
        #MSG action bottons ::on list selection--> LABEL: ECU TX - ECU RX - frame rate + SA +DLC // modify selectred - remove selected - copy // add from csv file // export to csv file 
        #label MEssage INFO
        frameMSG3a = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameMSG3a.grid(row=4, column=2,  padx=5, pady=3, sticky="nsew")
        MSGname_label = tk.Label(frameMSG3a, text="MSG name").pack(fill='x', side='left')
        self.MSGname_text = tk.Entry(frameMSG3a)
        self.MSGname_text.pack(fill='x',side='left')

        frameMSG3b = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameMSG3b.grid(row=5, column=2,  padx=5, pady=3, sticky="nsew")
        MSGname_label = tk.Label(frameMSG3b, text="ECU RX").pack(fill='x', side='left')
        self.MSGRX_text = tk.Entry(frameMSG3b)
        self.MSGRX_text.pack(fill='x',side='left')

        frameMSG3c = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameMSG3c.grid(row=6, column=2,  padx=5, pady=3, sticky="nsew")
        MSGname_label = tk.Label(frameMSG3c, text="ECU TX").pack(fill='x', side='left')
        self.MSGTX_text = tk.Entry(frameMSG3c)
        self.MSGTX_text.pack(fill='x',side='left')
        self.MSGECU_TX_read_label = tk.Label(frameMSG3c, text="nop")
        self.MSGECU_TX_read_label.pack(fill='x', side='left')
        
        frameMSG3d = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameMSG3d.grid(row=7, column=2,  padx=5, pady=3, sticky="nsew")
        MSGname_label = tk.Label(frameMSG3d, text="MSG SA").pack(fill='x', side='left')
        self.MSGSA_text = tk.Entry(frameMSG3d)
        self.MSGSA_text.pack(fill='x', side='left')
        self.MSGESA_read_label = tk.Label(frameMSG3d, text="nop")
        self.MSGESA_read_label.pack(fill='x', side='left')
        self.MSGSA_text.bind("<KeyRelease>", on_key)

        frameMSG3e = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameMSG3e.grid(row=8, column=2,  padx=5, pady=3, sticky="nsew")
        MSGname_label = tk.Label(frameMSG3e, text="MSG DLC").pack(fill='x', side='left')
        self.MSGDLG_text = tk.Entry(frameMSG3e)
        self.MSGDLG_text.pack(fill='x', side='left')

        frameMSG3f = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameMSG3f.grid(row=9, column=2,  padx=5, pady=3, sticky="nsew")
        MSGrate_label = tk.Label(frameMSG3f, text="MSG rate").pack(fill='x', side='left')
        self.MSGrate_text = tk.Entry(frameMSG3f)
        self.MSGrate_text.pack(fill='x', side='left')

        frameMSG3g = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameMSG3g.grid(row=10, column=2,  padx=5, pady=3, sticky="nsew")
        MSGcomment_label = tk.Label(frameMSG3g, text="MSG comment").pack(fill='x', side='left')
        self.MSGcomment_text = tk.Entry(frameMSG3g)
        self.MSGcomment_text.pack(fill='x', side='left')
        
        #from textbox to dbc in memory
        frameMSG4a = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameMSG4a.grid(row=4, column=3,  padx=5, pady=3, sticky="nsew")
        update_MSG= tk.Button(frameMSG4a, text="MSG -> dbc", command=self.update_MSG_in_dbc).pack(fill='x', padx=5)
        
        #read cvs for addiitonal messages + show example of csv file
        frameMSG4b = tk.Frame(container_newmatrix,   bg=f"#000000")
        frameMSG4b.grid(row=5, column=3,  padx=5, pady=3, sticky="nsew")
        pulsante2= tk.Button(frameMSG4b, text="MSG list <-- csv", command=self.load_csv).pack( fill='x',padx=5, side='left')
        pulsante3= tk.Button(frameMSG4b, text="csv example", command=self.showMessageCSVexample).pack( padx=5)
        
        #print list of message on shell
        frameMSG4c = tk.Frame(container_newmatrix,   bg=f"#000000")
        frameMSG4c.grid(row=6, column=3,  padx=5, pady=3, sticky="nsew")
        pulsante4= tk.Button(frameMSG4c, text="print info dbc", command=self.print_message_info).pack(fill='x', padx=5)
        #duplicate message
        frameMSG4d = tk.Frame(container_newmatrix,   bg=f"#000000")
        frameMSG4d.grid(row=7, column=3,  padx=5, pady=3, sticky="nsew")
        pulsante4= tk.Button(frameMSG4d, text="Duplicate Message", command=self.duplicate_MSG_in_dbc).pack(fill='x', padx=5)
        #Delte message
        frameMSG4d = tk.Frame(container_newmatrix,   bg=f"#000000")
        frameMSG4d.grid(row=8, column=3,  padx=5, pady=3, sticky="nsew")
        pulsante4= tk.Button(frameMSG4d, text="Delete Message", command=self.delete_MSG_from_dbc).pack(fill='x', padx=5)
        """
          ====== ROW4 Signal elements management
        """
        #frames in row 4 [grid row 3]:[name][list box of element][detail of element][action botton]
        #name
        frameSGN1 = tk.Frame(container_newmatrix, width=100, bg=f"#e0e0e1")
        frameSGN1.grid(row=12, column=0, rowspan=2, padx=5, pady=5, sticky="nsew")
        label_frame2=tk.Label(frameSGN1, text="Signal").place( relwidth=1, relheight=1)
        
        #signal list in selected message 
        frameSGN2 = tk.Frame(container_newmatrix,  bg=f"#e0e0e1")
        frameSGN2.grid(row=12, column=1,rowspan=11, padx=5, pady=5, sticky="nsew")
        self.listboxSGN = tk.Listbox(frameSGN2, height=10)
        self.listboxSGN.pack(fill='x', pady=5,expand=True)
        self.listboxSGN.bind('<Button-1>', self.refresh_SGNtextbox_single)
        #self.listboxSGN.bind('<Button-1>', self.refresh_SGNlistbox_single)
 

        #SGN action bottons ::on list selection--> LABEL: ECU TX - ECU RX - frame rate + SA +DLC // modify selectred - remove selected - copy // add from csv file // export to csv file 
        #label MEssage INFO
        frameSGN3a = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3a.grid(row=12, column=2,  padx=5, pady=3, sticky="nsew")
        SGNname_label = tk.Label(frameSGN3a, text="SGN name").pack(fill='x', side='left')
        self.SGNname_text = tk.Entry(frameSGN3a)
        self.SGNname_text.pack(fill='x',side='left')

        frameSGN3b = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3b.grid(row=13, column=2,  padx=5, pady=3, sticky="nsew")
        SGNname_label = tk.Label(frameSGN3b, text="SGN start bit").pack(fill='x', side='left')
        self.SGNSB_text = tk.Entry(frameSGN3b)
        self.SGNSB_text.pack(fill='x',side='left')
        
        frameSGN3c = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3c.grid(row=14, column=2,  padx=5, pady=3, sticky="nsew")
        SGNname_label = tk.Label(frameSGN3c, text="SGN size").pack(fill='x', side='left')
        self.SGNsize_text = tk.Entry(frameSGN3c)
        self.SGNsize_text.pack(fill='x',side='left')

        frameSGN3d = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3d.grid(row=15, column=2,  padx=5, pady=3, sticky="nsew")
        SGNname_label = tk.Label(frameSGN3d, text="SGN Value type").pack(fill='x', side='left')
        self.SGNVT_text = tk.Entry(frameSGN3d)
        self.SGNVT_text.pack(fill='x',side='left')

        frameSGN3e = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3e.grid(row=16, column=2,  padx=5, pady=3, sticky="nsew")
        SGNname_label = tk.Label(frameSGN3e, text="SGN Factor").pack(fill='x', side='left')
        self.SGNfac_text = tk.Entry(frameSGN3e)
        self.SGNfac_text.pack(fill='x',side='left')
        self.SGNECU_TX_read_label = tk.Label(frameSGN3e, text="nop")
        self.SGNECU_TX_read_label.pack(fill='x', side='left')
        
        frameSGN3f = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3f.grid(row=17, column=2,  padx=5, pady=3, sticky="nsew")
        SGNname_label = tk.Label(frameSGN3f, text="SGN Offset").pack(fill='x', side='left')
        self.SGNoff_text = tk.Entry(frameSGN3f)
        self.SGNoff_text.pack(fill='x', side='left')

        frameSGN3g = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3g.grid(row=18, column=2,  padx=5, pady=3, sticky="nsew")
        SGNname_label = tk.Label(frameSGN3g, text="SGN Min").pack(fill='x', side='left')
        self.SGNmin_text = tk.Entry(frameSGN3g)
        self.SGNmin_text.pack(fill='x', side='left')

        frameSGN3h = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3h.grid(row=19, column=2,  padx=5, pady=3, sticky="nsew")
        SGNcomment_label = tk.Label(frameSGN3h, text="SGN Max").pack(fill='x', side='left')
        self.SGNmax_text = tk.Entry(frameSGN3h)
        self.SGNmax_text.pack(fill='x', side='left')

        frameSGN3i = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3i.grid(row=20, column=2,  padx=5, pady=3, sticky="nsew")
        SGNcomment_label = tk.Label(frameSGN3i, text="SGN Unix").pack(fill='x', side='left')
        self.SGNunit_text = tk.Entry(frameSGN3i)
        self.SGNunit_text.pack(fill='x', side='left')

        frameSGN3l = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3l.grid(row=21, column=2,  padx=5, pady=3, sticky="nsew")
        SGNcomment_label = tk.Label(frameSGN3l, text="SGN Multiplex").pack(fill='x', side='left')
        self.SGNmux_text = tk.Entry(frameSGN3l)
        self.SGNmux_text.pack(fill='x', side='left')

        frameSGN3m = tk.Frame(container_newmatrix,   bg=f"#e0e0e1")
        frameSGN3m.grid(row=22, column=2,  padx=5, pady=3, sticky="nsew")
        SGNcomment_label = tk.Label(frameSGN3m, text="SGN Receivers").pack(fill='x', side='left')
        self.SGNrx_text = tk.Entry(frameSGN3m)
        self.SGNrx_text.pack(fill='x', side='left')
        #buttons
        
        frameSGN4n = tk.Frame(container_newmatrix,   bg=f"#000001")
        frameSGN4n.grid(row=12, column=3,  padx=5, pady=3, sticky="nsew")
        update_MSG= tk.Button(frameSGN4n, text="SGN -> dbc", command=dummyfunction_int).pack(fill='x', padx=5)
        
        frameSGN4o = tk.Frame(container_newmatrix,   bg=f"#000000")
        frameSGN4o.grid(row=13, column=3,  padx=5, pady=3, sticky="nsew")
        pulsante2= tk.Button(frameSGN4o, text="SGN list <-- csv", command=self.load_signal_csv).pack( fill='x',padx=5, side='left')
        pulsante3= tk.Button(frameSGN4o, text="SGN csv example", command=self.showMessageCSVexample).pack( padx=5)
        
        frameSGN4p = tk.Frame(container_newmatrix,   bg=f"#000000")
        frameSGN4p.grid(row=14, column=3,  padx=5, pady=3, sticky="nsew")
        pulsante4= tk.Button(frameSGN4p, text="pulsante5", command=self.dummyfunction).pack(fill='x', padx=5)
        """"""
        """
          ====== ROW4 informational elements
        """
        #information data
        #open dbc file/project - open csv for ECU- open csv for messages- open csv for signsl
        #working dbc file 
        frameINFO1 = tk.Frame(container_newmatrix, width=100)
        frameINFO1.grid(row=23, column=0, padx=5, pady=1, sticky="nsew")
        tk.Label(frameINFO1, text="working dbc :").pack(fill='x', side='left')
        self.label_info1=tk.Label(frameINFO1, text="none")
        self.label_info1.pack(fill='x', side='left')
        #CSV files: ECU
        frameINFO2 = tk.Frame(container_newmatrix, width=100)
        frameINFO2.grid(row=24, column=0, padx=5, pady=1, sticky="nsew")
        tk.Label(frameINFO2, text="csv source for ECU:").pack(fill='x', side='left')
        self.label_info2=tk.Label(frameINFO2, text="none")
        self.label_info2.pack(fill='x', side='left')
        #CSV files: message
        frameINFO3 = tk.Frame(container_newmatrix, width=100)
        frameINFO3.grid(row=25, column=0, padx=5, pady=1, sticky="nsew")
        tk.Label(frameINFO3, text="csv source for messages:").pack(fill='x', side='left')
        self.label_info3=tk.Label(frameINFO3, text="none")
        self.label_info3.pack(fill='x', side='left')
        #CSV files: signal
        frameINFO4 = tk.Frame(container_newmatrix, width=100)
        frameINFO4.grid(row=26, column=0, padx=5, pady=1, sticky="nsew")
        tk.Label(frameINFO4, text="csv source for signals:").pack(fill='x', side='left')
        self.label_info4=tk.Label(frameINFO4, text="none")
        self.label_info4.pack(fill='x', side='left')
    
    def clean_MSGtextbox_nemmatrix(self):
        """
        Docstring for clean_tesxtbox_nemmatrix
        clean all the MSG textbox in "NEW Matrix" TAB
        :param self: Description
        """
        #clean message text field
        self.MSGname_text.delete(0,tk.END)
        self.MSGRX_text.delete(0,tk.END)
        self.MSGTX_text.delete(0,tk.END)
        self.MSGSA_text.delete(0,tk.END)
        self.MSGESA_read_label.config(text="nop")
        self.MSGDLG_text.delete(0,tk.END)
        self.MSGrate_text.delete(0,tk.END)
        self.MSGcomment_text.delete(0,tk.END)


    def clean_SGNtextbox_nemmatrix(self):
        """
        Docstring for clean_tesxtbox_nemmatrix
        clean all the SGN textbox in "NEW Matrix" TAB
        :param self: Description
        """

        #clean signal text field
        self.SGNVT_text.delete(0,tk.END)
        self.SGNfac_text.delete(0,tk.END)
        self.SGNoff_text.delete(0,tk.END) 
        self.SGNmin_text.delete(0,tk.END) 
        self.SGNmax_text.delete(0,tk.END) 
        self.SGNunit_text.delete(0,tk.END)
        self.SGNmux_text.delete(0,tk.END)   
        self.SGNrx_text.delete(0,tk.END) 
        self.SGNname_text.delete(0,tk.END)
        self.SGNSB_text.delete(0,tk.END)
        self.SGNsize_text.delete(0,tk.END)


    def dummyfunction(self):
        print(f"Function NOT implemented")
        print("dummyfunction. END")

    def print_class_feature(self, class_object):
        print(f"--print_class_feature___{class_object}")
        print(f" instance.__class__.__doc__) {class_object.__class__.__doc__}")
        print(f" dir(instance)) {dir(class_object)}")
        for attr_name in dir(class_object):
            attr = getattr(class_object, attr_name)
            if callable(attr) and not attr_name.startswith("__"):
                print("\n")
                print(f"Method: {attr_name}")
                print("\n")
                print(f"Description: {attr.__doc__}\n")
                print("\n")
        print("----END print_class_feature____")

    def print_class_feature2(self, class_object):
        print(f"--print_class_feature2___{class_object}")      
        attributes = []
        methods = []
        for name in dir(class_object):
            if name.startswith("__"):  # skip dunder methods
                continue
            value = getattr(class_object, name)
            if callable(value):
                methods.append(name)
            else:
                attributes.append(name)
        print("Attributes:", attributes)
        print("\n")
        print("Methods:", methods)
        print("\n")
        print("----END print_class_feature2____")
    
    
    def get_or_create_frame(self, name: str, can_id: int = None):
        """
        Docstring for get_or_create_frame
        #get or create the message
        #INPUT message name as string TODO or ID
        #ACTION if message present in dbnew  --> return the message (from dbnew)
        #ACTION if message NOT present in dbnew  --> create it and return the message (from dbnew)
        :param self: Description
        :param name: Description
        :type name: str
        :param can_id: Description
        :type can_id: int
        """
        frameMSG = self.dbnew.frame_by_name(name)
        #if frameMSG is not None:
        #    if frameMSG.name == name:
        #        print(f"get_or_create_frame {frameMSG.name} = {name}")
        #MSGnew=False
        if frameMSG is None:
            frameMSG = canmatrix.Frame(name=name)
            self.dbnew.add_frame(frameMSG)  # add once
            MSGnew=True
            print(f" get_or_create_frame-CREATING MSG  {frameMSG.name}")
        else:
            print(f" get_or_create_frame- MSG present  {frameMSG.name}")
            MSGnew=False
        #if can_id is not None: //frame = db.frame_by_id(can_id)
        #    frameMSG.arbitration_id = canmatrix.ArbitrationId(id=can_id)
        
        return MSGnew, frameMSG


    def get_frame_by_address(self, address: int):
        """
        Docstring for get_frame_by_address
        
        :param self: Description
        :param address: in_arbitration_id.id
        :type address: int
        """
        arb_obj = canmatrix.ArbitrationId(id=address, extended=True)
        framecheck = self.dbnew.frame_by_id(arb_obj)
        if framecheck:
            framename=  framecheck.name
            framefound = True
            messagebox.showerror("Error" , f"Other message with same CAN ID! {framename} with CAN id {framename.arbitration_id.id} ")
        else:
            framename=  None
            framefound = False
        return framefound, framename
    

    # works with Newer CanMatrix API (preferred, where available)
    def verify_message_in_dbc(self, messageName):        
        if self.dbnew:
            frame = getattr(self.dbnew, "frame_by_name", None)
            exists_by_name = frame(messageName) is not None if frame else self.dbnew.frames.get(messageName) is not None
            print(f"verify_message_in_dbc for message: {messageName} --> {exists_by_name}-")  # True if present
        else:
            print(f"verify_message_in_dbc : tentative to check message presence without dbc in memory!") 
    
    #verify what message in dbc memory
    def print_list_message_in_dbc(self) -> None:
        if self.dbnew:
            for framename in self.dbnew.frames:
                print(f"print_list_message_in_dbc currently in memory dbc: {framename.name}--")
                # enable to list signal: self.print_list_signal_in_dbc(framename)  
                self.print_MSG_param_indbc(framename.name)
                #print ("FINITO CON print_MSG_param_indbc")
                #self.print_MSG_param_indbc_due(framename.name)
                #print ("FINITO CON print_MSG_param_indbc_due")
                #self.print_MSG_param_indbc_tre(framename.name)
                print ("FINITO CON print_MSG_param_indbc_tre")
        else:
            print(f"verify_message_in_dbc : tentative to check message presence without dbc in memory!") 

    #verify what message in dbc memory
    def print_message_info(self) -> None:
        if self.dbnew:
            target_frame = self.dbnew.frame_by_name("TSC1")
            print("-------------------TSC1--------print_class_feature--------------------------")
            self.print_class_feature(target_frame)
            print("-------------------TSC1--------print_class_feature2--------------------------")
            self.print_class_feature2(target_frame)
            print("======================================================")
            target_frame = self.dbnew.frame_by_name("TSC1VE")
            print("-------------------TSC1VE--------print_class_feature--------------------------")
            self.print_class_feature(target_frame)
            print("-------------------TSC1VE--------print_class_feature2--------------------------")
            self.print_class_feature2(target_frame)
            print("======================================================")
 
    
    def print_list_signal_in_dbc(self, messageName):
        """
        Docstring for print_list_signal_in_dbc
        #verify what signal in the specific message in dbc memory
        #INPUT: message name as string TODO or  CANmessage name from dbc in memory
        :param self: Description
        :param messageName: Description
        """
        if self.dbnew:
            #target_frame = canmatrix.Frame(name=messageName)
            #target_frame = self.dbnew.
            for signal in messageName: 
                print(f" print_list_signal_in_dbc  signal  {signal.name}")
        else:
            print(f"verify_message_in_dbc : tentative to check message presence without dbc in memory!") 
    
    #print message characteristic for  message in dbc memory
    #INPUT: message name as string TODO or  CANmessage name from dbc in memory
    def print_MSG_param_indbc_due(self, messageName):
        #tx_list = getattr(target_frame, "transmitters", [])
        #rx_list = getattr(target_frame, "receivers", [])
        if self.dbnew:
            target_frame = self.dbnew.frame_by_name(messageName)
            if target_frame:
                # See all attributes & methods (includes inherited ones)
                print([n for n in dir(target_frame) if not n.startswith("_")])
                # See the instance dictionary (most data fields)
                print(vars(target_frame))   # or: print(target_frame.__dict__)
        else:
            print(f"print_MSG_data_indbc : tentative to check message presence without dbc in memory!") 
            

    def print_MSG_param_indbc_tre(self, messageName):
        #tx_list = getattr(target_frame, "transmitters", [])
        #rx_list = getattr(target_frame, "receivers", [])
        if self.dbnew:
            target_frame = self.dbnew.frame_by_name(messageName)
            if target_frame:
                print(f"target_frame.attributes {target_frame.attributes}")
                print(f"target_frame.attributes.get(GenMsgCycleTime) {target_frame.attributes.get("GenMsgCycleTime")}")
                print(f"print_MSG_data_indbc target_frame cycle_time :{target_frame.cycle_time}")
                
                print(f"target_frame.attributes.get(GenMsgSendType) {target_frame.attributes.get("GenMsgSendType")}")
                #'GenMsgCycleTime': '1000', 'VFrameFormat': 'J1939PG'
                tx_list = getattr(target_frame, "transmitters", [])
        else:
            print(f"print_MSG_data_indbc : tentative to check message presence without dbc in memory!") 
             
            """
            for i in  ['compound_extended_mask', 'extended_id_mask', 'j1939_destination', 'j1939_dp', 'j1939_edp', 'j1939_pdu_format', 'j1939_pf', 'j1939_pgn', 'j1939_priority', 'j1939_ps', 'j1939_source',  'j1939_tuple', 'pgn', 'standard_id_mask']:
                value = getattr(target_frame.arbitration_id, i, None)  # None if attribute doesn't exist
                print(f"print_MSG_data_indbc {i}: {value}")
            """

    #print message characteristic for  message in dbc memory
    #INPUT: message name as string TODO or  CANmessage name from dbc in memory
    def print_MSG_param_indbc(self, messageName):
        if self.dbnew:
            target_frame = self.dbnew.frame_by_name(messageName)
            if target_frame:
                # target_frame= canmatrix.Frame(name=messageName)
                print(f"print_MSG_data_indbc target_frame name :{target_frame.name} ")
                print(f"print_MSG_data_indbc cycle_time :{target_frame.cycle_time}")
                print(f"print_MSG_data_indbc target_frame arbitration_id.id :{target_frame.arbitration_id.id}-")
                print(f"print_MSG_data_indbc target_frame size :{target_frame.size}-")
                print(f"print_MSG_data_indbc target_frame comment :{target_frame.comment} ")
                print(f"print_MSG_data_indbc arbitration_id.extended :{target_frame.arbitration_id.extended}")
                print(f"print_MSG_data_indbc target_frame receivers :{target_frame.receivers} -")
                print(f"print_MSG_data_indbc transmitters :{target_frame.transmitters}")
                print(f"print_MSG_data_indbc target_frame is_fd :{target_frame.is_fd} - ")
                print(f"signals :{target_frame.signals}")
                
        else:
            print(f"print_MSG_data_indbc : tentative to check message presence without dbc in memory!") 

   
    def write_MSG_param_indbc(self, in_name, in_arbitration_id_id=None, in_arbitration_id_extended=None,
                              in_cycle_time=None,  in_size=None , in_comment=None ,in_receivers=None ,in_transmitters=None,
                              in_is_fd=None):
        """
        Docstring for write_MSG_param_indbc
        #Write MSG parameter in dbc
        #DATA (global) dbcnew
        #INPUT message name as selector of message to write
        #INPUT all parameter
        :param self: Description
        :param in_name:                     name                        # str: Frame/message name (e.g., "EngineStatus")
            (arbitration_id) # canmatrix.ArbitrationId: holds the CAN ID and flags
        :param in_arbitration_id_id:        (arbitration_id.id)         # int: numeric CAN ID (e.g., 0x123)
        :param in_arbitration_id_extended:  (arbitration_id.extended)   # bool: True for 29-bit (extended), False for 11-bit (standard)
        :param in_cycle_time:               cycle_time                  # Optional[int]: transmit period in ms (if used in your flow)
        :param in_size:                     size                        # int: DLC (data length) in bytes (0..8 for classic CAN, up to 64 for CAN FD)
        :param in_comment:                  comment                     # Optional[str]: free-text comment/description
        :param in_receivers:                receivers                   # list[str]: (some toolflows store at signal-level; frame may have this list)
        :param in_transmitters:             transmitters                # list[str]: ECUs that transmit the frame
        :param in_is_fd:                    is_fd                       # Optional[bool]: True if CAN FD frame (depending on version)
                                            is_j1939=True
                                            target_frame.signals        # list[canmatrix.Signal]: signals contained in the frame
        """
        print(f"write_MSG_param_indbc")
        if self.dbnew:
            target_frame = self.dbnew.frame_by_name(in_name)
            if target_frame:
                #target_frame.name=in_name
                if in_cycle_time is not None: 
                    target_frame.cycle_time=in_cycle_time
                if in_arbitration_id_id is not None: 
                    foundret, namegot = self.get_frame_by_address(in_arbitration_id_id)
                    if foundret and target_frame.name != namegot:
                        messagebox.showerror("Error" , f"Other message with same CAN ID! {target_frame.name}")
                    else:
                        target_frame.arbitration_id.id=in_arbitration_id_id
                if in_arbitration_id_extended is not None: 
                    target_frame.arbitration_id.extended=in_arbitration_id_extended
                else:
                    #force to extended
                    target_frame.arbitration_id.extended=True
                    #print(f"write_MSG_param_indbc target_frame.arbitration_id.extended {target_frame.arbitration_id.extended}")
                if in_size is not None: 
                    target_frame.size=in_size
                    #print(f"write_MSG_param_indbc target_frame.size {target_frame.size}")
                if in_comment is not None: 
                    target_frame.comment=in_comment
                    #print(f"target_frame.comment {target_frame.comment}")
                if in_receivers is not None: 
                    target_frame.receivers=in_receivers
                    #print(f"target_frame.receivers {target_frame.receivers}")
                if in_transmitters is not None: 
                    target_frame.transmitters=in_transmitters
                    #print(f"target_frame.transmitters {target_frame.transmitters}")
                target_frame.is_fd=False
                target_frame.is_j1939=True
                #attribute:
                #target_frame.add_attribute("VFrameFormat", "J1939PG")  # or StandardCAN ExtendedCAN, J1939PG
                #target_frame.add_attribute("VFrameFormat", int(3))  # or StandardCAN ExtendedCAN, J1939PG
        else:
            print(f"print_MSG_data_indbc : tentative to check message presence without dbc in memory!")
            messagebox.showerror("Error" , "Missing dbc project!") 
        #print(f"print_MSG_data_indbc target_frame size : signals :{target_frame.signals}")

    
    
    def defineECUTX_selected_MSG(self, message2update):
        """
        Docstring for defineECUTX_selected_MSG
        #cicle over message to be added, to define the ECU TX
        #in this function: from self.check_vars get all message selected and cycle
        #at each cycle run open the listbox forECU TX selection    
        :param self: Description
        :param message2update: Description
        """
        print(f"defineECUTX_selected_MSG ")
        #print(f"elemento 1 di check_vars  {self.check_vars[1]}")

        # loop over messages in SGNdata df
        for selectedidx, (var, value) in enumerate(self.check_vars):
            #print(f"defineECUTX_selected_MSG cycling {selectedidx}")
            if var.get():
                #print(f"LIST of selected message {value}")
                MSG_value_rx=value.split("|")
                MSG_name = MSG_value_rx[0].strip()
                returnvalid = self.defineECUtransmitter(MSG_name)
                #print(f"defineECUTX_selected_MSG returned {returnvalid} for message:{MSG_name}-")
                if returnvalid:
                    print(f" processed message:{MSG_name}-VALID")
                    #return True
                else:
                    var.set(False)
                    print(f" processed message:{MSG_name}-NOT VALID")
                    #self.check_vars.remove(self.check_vars[selectedidx])
                    #return False

    #NOT USED
    def crate_selected_messages(self) -> None:
        """
        Docstring for crate_selected_messages
        cycle over all selected messages and create if not already in dbnew
        :param self: Description
        """
        print(f"crate_selected_messages")
        # loop over messages in SGNdata df
        for selectedidx, (var, value) in enumerate(self.check_vars):
        #for var, value in self.check_vars:
            if var.get():
                MSG_value_rx=value.split("|")
                MSG_name = MSG_value_rx[0].strip()
                isnewMSG, frame_csv=self.get_or_create_frame(MSG_name)
                print(f"crate_selected_messages new message:{isnewMSG} - name:{frame_csv.name}-")
    
    def addSignal4selected_MSG(self, message2update) -> None:
        """
        Docstring for addSignal4selected_MSG
        cicle over message list to be added, 
        for each message call function to select signals to be added 
        
        :param self: Description
        :param message2update: Description not used
        """
        print(f"addSignal4selected_MSG")
        # loop over messages in SGNdata df
        for selectedidx, (var, value) in enumerate(self.check_vars):
        #for var, value in self.check_vars:
            if var.get():
                MSG_value_rx=value.split("|")
                MSG_name = MSG_value_rx[0].strip()
                self.display_single_signal_checkboxes(MSG_name)
                print(f" processed message:{MSG_name}-")
                
    
    def defineECUtransmitter(self, selectMSGECUTX):
        """
        Docstring for defineECUtransmitter
        #open window to associate transmitter ECU to message to be added in dbc
        #for each message selected definr the ECU transmitter
        #INPUT  selectMSGECUTX selected message from checkbox list (check_vars is defined @ class level) - the messages are strings
        #DATA use dbc open in NEW matrix window "dbnew" (dbnew is defined @ class level)
        #ACTION add in database the message selected in checkbox win _add in dbcnew in memory 
        #ACTION update messages listbox
        :param self: Description
        :param selectMSGECUTX: Description
        """

        def ECU_select_function() :
            print("defineECUtransmitter -> ECU_select_function")
            selected_value = comboboxECU.get()
            if not selected_value:
                selection_valid=False
                messagebox.showerror("Error", "TX ecu not selected ")
            else:
                #print(f"ECU_select_function {selected_value }")
                ecu = next((e for e in self.dbnew.ecus if e.name == selected_value), None)
                #print(f"namer {ecu.name}")
                #print(f"name type {type(ecu.name)}")

                ECUsourceADDR= ecu.attributes.get("NmStationAddress")
                if ECUsourceADDR.isdigit():
                    ECUsourceADDR_item=int(ECUsourceADDR)
                MSG_PGN = self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == selectMSGECUTX, 'PGN']
                MSG_prio= self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == selectMSGECUTX, 'Default Priority']
                MSG_PGN_item=MSG_PGN.item()
                MSG_prio_item=MSG_prio.item()
                #print(f"ECU_select_function MSG_prio {MSG_prio_item}")
                #print(f"ECU_select_function PGN {MSG_PGN_item}")
                #print(f"ECU_select_function SA ECU {ECUsourceADDR}")
                
                MSG_CANid=self.j1939_canid_from_pgn_SA_prio(MSG_PGN_item, MSG_prio_item ,ECUsourceADDR_item)
                #print(f"ECU_select_function MSG_CANid {MSG_CANid}")
                #print(f"ECU_select_function MSG_CANid hex as string 0x{MSG_CANid:08X}")
                #print(f"ECU_select_function MSG_CANid hex as hex() {hex(MSG_CANid)}")
                
                arb_obj = canmatrix.ArbitrationId(id=MSG_CANid, extended=True)
                framecheck = self.dbnew.frame_by_id(arb_obj)
                #print(f"before framecheck ECU_select_function message working  {selectMSGECUTX}")
                #print(f"before framecheck ECU_select_function MSG_CANid {MSG_CANid}")
                #print(f"before framecheck ECU_select_function framecheck.id {framecheck}")
                if framecheck == None:
                    self.selection_valid=True
                    isnewMSG, frame_csv=self.get_or_create_frame(selectMSGECUTX)
                    print(f"ECU_select_function new message:{isnewMSG} - name:{frame_csv.name}-")
                    self.write_MSG_param_indbc(selectMSGECUTX, in_arbitration_id_id=MSG_CANid, in_arbitration_id_extended=True,
                              in_cycle_time=None,  in_size=None , in_comment=None ,in_receivers=None ,in_transmitters=[ecu.name],
                              in_is_fd=None)
                else:
                    self.selection_valid=False
                    print(f"ECU_select_function NOT valid message new message:{selectMSGECUTX} - name:{framecheck}-")
                    messagebox.showinfo("Error" , f"Other message with same CAN ID!{framecheck}")
            detail_win_ECU.destroy()
            

        #open window to associate transmitter ECU to message to be added in dbc
        print("defineECUtransmitter")
        self.selection_valid=False
        detail_win_ECU = tk.Toplevel(self.notebook)
        #detail_win_loop = tk.Tk()
        detail_win_ECU.title(f"Select signal for {selectMSGECUTX} Message")
        detail_win_ECU.geometry("400x500")
        canvas_loop = tk.Canvas(detail_win_ECU)
        scrollbar_loop = ttk.Scrollbar(detail_win_ECU, orient="vertical", command=canvas_loop.yview)
        scrollable_frame_loop = ttk.Frame(canvas_loop)
        scrollable_frame_loop.bind(
            "<Configure>",
            lambda e: canvas_loop.configure(
                scrollregion=canvas_loop.bbox("all")
            )
        )
        canvas_loop.create_window((0, 0), window=scrollable_frame_loop, anchor="nw")
        canvas_loop.configure(yscrollcommand=scrollbar_loop.set)            # Abilita lo scroll con la rotellina del mouse
        def _on_mousewheel(event):
            widget = event.widget
            # Only act if the widget supports yview (Canvas, Text, etc.)
            if getattr(widget, "yview", None) and widget.winfo_exists():
                # Windows: event.delta is typically ±120 per notch
                widget.yview_scroll(-int(event.delta / 120), "units")
            #canvas_loop.yview_scroll(int(-1 * (event.delta / 120)), "units")
            
        canvas_loop.bind_all("<MouseWheel>", _on_mousewheel)  # Windows/macOS
        canvas_loop.pack(side="left", fill="both", expand=True)
        scrollbar_loop.pack(side="right", fill="y")

        avialbleECUindbc=[]
        if self.dbnew:
            for ecu in self.dbnew.ecus:
                #if filtro.lower() in ecu.name.lower():
                #print(f"defineECUtransmitter ECU name {ecu.name}")
                avialbleECUindbc.append(ecu.name)
            #print(f"defineECUtransmitter ECU LIST {avialbleECUindbc}")
        #comboboxECU = ttk.Combobox(scrollable_frame_loop, values=["Opzione 1", "Opzione 2", "Opzione 3"])
        comboboxECU = ttk.Combobox(scrollable_frame_loop, values=avialbleECUindbc)
        comboboxECU.pack(fill='x', pady=5)
        print_button_loop = tk.Button(scrollable_frame_loop, text="Select ECU TX", command=ECU_select_function)
        print_button_loop.pack(pady=10, side='left')

        self.notebook.wait_window(detail_win_ECU)
        print(f"defineECUtransmitter -> ECU_select_function : returning {self.selection_valid} for message {selectMSGECUTX}")
        return self.selection_valid

    
    def new_Messagein_dbc(self) -> None:
        """
        Docstring for new_Messagein_dbc
        #INPUT  selected message from checkbox list - the messages are strings
        #DATA use dbc open in NEW matrix window "dbnew"
        #ACTION add in database the message selected in checkbox win _add in dbcnew in memory 
        #ACTION update messages listbox
        :param self: Description
        """
        print(f"newMessagein_dbc")
        #Cycle over selected messages 
        selectedidx=0
        len_check_vars=len(self.check_vars)
        for selectedidx, (var, value) in enumerate(self.check_vars):
        #for var, value in self.check_vars:
            if var.get():
                MSG_value_rx=value.split("|")
                MSG_name = MSG_value_rx[0].strip()
                #self.showMessageCSVexample()
                
                #print(f"newMessagein_dbc working on message         VAR {var}")
                #print(f"newMessagein_dbc working on message         value {value}")
                #print(f"newMessagein_dbc working on message         MSG_name -{MSG_name}- iteration {selectedidx}")       
                #print(f"newMessagein_dbc working on message         DF head -{self.DATAFRAMEMSGdata['PG Acronym']}-")
                MSG_PGN = self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == MSG_name, 'PGN']
                if MSG_PGN.empty:
                    print(f"MSG_PGNEMPTYYYYYYY")
                else:
                    print(f"MSG_PGN {MSG_PGN.values}")
                    print(f"MSG_PGN[selectedidx] {MSG_PGN[selectedidx]}")
                MSG_PGN_indexed=MSG_PGN[selectedidx]

                MSG_trans_rate = self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == MSG_name, 'FINAL rate']
                MSG_trans_rate_indexed=MSG_trans_rate[selectedidx]
                #print(f"TYPE OF MSG_trans_rate {type(MSG_trans_rate)}")
                ##print(f"MSG_trans_rate [selectedidx] -{MSG_trans_rate[selectedidx]}-")
                #print(f"MSG_trans_rate -{MSG_trans_rate.values}-")
                #print(f"LENGTH OF MSG_trans_rate {len(MSG_trans_rate)}")
                
                MSG_cycle=self.converti_in_ms(MSG_trans_rate[selectedidx])
                #print(f"MSG_cycle {type(MSG_cycle)}")
                #print(f"MSG_cycle {MSG_cycle}")
                #not e series print(f"LENGTH OF MSG_cycle {len(MSG_cycle)}")
                MSG_size= self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == MSG_name, 'PG Data Minimum Length']
                MSG_size_indexed=MSG_size[selectedidx]
                #print(f"MSG_size {type(MSG_size)}")
                #print(f"MSG_size {MSG_size.values}")
                #MSG_SA=  "0x00aabb00" # to be calculated - need TX selction self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == MSG_name, 'PGN']
                #print(f"MSG_ sourcer address update from next function")
                #MSG_SA_requested= self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == MSG_name, 'SA_req']
                #print(f"MSG_SA_requested {MSG_SA_requested}")
                #MSG receiver not managed
                #MSG_prio= self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == MSG_name, 'Default Priority']
                #print(f"MSG_prio {MSG_prio}")
                MSG_comm= self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == MSG_name, 'Comment']
                MSG_comm_indexed=MSG_comm[selectedidx]
                #print(f"MSG_comm {MSG_comm}")
                #isnewMSG, frame_csv=self.get_or_create_frame(MSG_name) zzzzzzzzz
                #print(f" newMessagein_dbc frame name checked {frame_csv.name}")
                #print(f" newMessagein_dbc the message is new: {isnewMSG}") zzzzzzzzz
                #                self.write_MSG_param_indbc(MSG_name, in_arbitration_id_id=None, in_arbitration_id_extended=None,
                #              in_cycle_time=MSG_cycle,  in_size=MSG_size_indexed , in_comment=MSG_comm_indexed ,in_receivers=None ,in_transmitters=None,
                #              in_is_fd=None)
                self.write_MSG_param_indbc(MSG_name, in_arbitration_id_id=None, in_arbitration_id_extended=None,
                              in_cycle_time=MSG_cycle,  in_size=MSG_size_indexed , in_comment=None ,in_receivers=None ,in_transmitters=None,
                              in_is_fd=None)

        #self.refresh_MSGlist_newmatrix()
        #self.print_list_message_in_dbc()

    #cicle over message to be added, display available signals,and add in dbc the  selected signals
    #in this function: from dataframe SGNdata (loaded from csv) get all message presente and cycle
    #at each cycle run open the checkbox for signal selection
    #TODO: check the messaga is already in dbnew, risk of dbc inconsistency 
    def messages4signal_in_dbc(self, message2update):
        print(f"messages4signal_in_dbc {message2update}")
        # loop over messages in SGNdata df
        
        # Get unique values as NumPy array
        unique_MSG_items = self.SGNdata['PG Acronym'].unique()
        # Iterate over the array = nparray of messages present in signal csv file
        for itemMSG in unique_MSG_items:
            #open checkbox win for signals selection for the current itemMSG 
            self.display_single_signal_checkboxes(itemMSG)
            print(f" processed message:{itemMSG}-")

    
    def newSignal_in_dbc(self, messagename4signal):
        """
        Docstring for newSignal_in_dbc
        Add signals to selected message
        input: global, list of signals selected fron checkbox win
        output: none
        ACTION1:  add in database the signals selected for specific message _ dbcnew in memory 
        data  dbc open in NEW matrix window "dbsnew"
        data self.check_vars_sig, list of signal checked in checkbox win 
        data self.SGNdata, pandas dataframe read from load_signal_csv
        :param self: Description
        :param messagename4signal: message name 
        """
        def np_to_clean_string(np_value):
            np_value_nan=False
            np_value_inf=False
            
            try:
                if np.isnan(np_value[0]):
                    np_value_nan=True
                    valid_np=False
                    print("is nan")
                if np.isinf(np_value[0]):
                    np_value_inf=True
                    valid_np=False
                    print("is invalid")
            except TypeError:
                pass
            #np_value_ret= np_value_temp.replace(" ", "") da gestire
            valid_np=True
            print(f"np_to_clean_string np_value :{np_value}")
            print(f"np_to_clean_string type np_value :{type(np_value)}")

            #if np.isnan(np_value) :
            if  np_value_nan or  np_value_inf or np_value[0]== "" :
                np_value_ret = ""
                valid_np=False
                print(f"np_to_clean_string ---------------empty :{np_value}")
            else:
                valid_np=True
                np_value_temp=str(np_value[0])
                np_value_ret=np_value_temp.strip()
            return valid_np, str(np_value_ret)

        print ("newSignal_in_dbc")
        #self.verify_message_in_dbc(messagename4signal)
        
        dbc_message = self.dbnew.frame_by_name(messagename4signal)
        #if existing is None:
        #target_frame = canmatrix.Frame(name=messagename4signal)
        #print(self.SGNdata.columns)
        selectedidx=0

        for selectedidx2, (var, valuenewSignal) in enumerate(self.check_vars_sig):
            print(f"CICLO -----------------------selectedidx-{selectedidx2}-")
                #for var, valuenewSignal in self.check_vars_sig:

            if var.get():
                """
                #valuenewSignal[0] = message name
                #valuenewSignal[1] = signal name
                #valuenewSignal[2] = SPN
                print(f"newSignal_in_dbc value0 {valuenewSignal[0]}")
                print(f"newSignal_in_dbc value1 {valuenewSignal[1]}")
                print(f"newSignal_in_dbc value2 {valuenewSignal[2]}")
                print(f"newSignal_in_dbc var {var}")
                if valuenewSignal[0] == messagename4signal:
                    print (f"newSignal_in_dbc, stesso messaggio {messagename4signal} = {valuenewSignal[0]}")
                """
                #MOTOROLA: is_little_endian=False
                print(f"newSignal_in_dbc value0 {valuenewSignal[0]}")
                print(f"newSignal_in_dbc value1 {valuenewSignal[1]}")
                print(f"newSignal_in_dbc value2 {valuenewSignal[2]}")
                print(f"newSignal_in_dbc newSignal_in_dbc messagename4signal {messagename4signal}")
                print(f"newSignal_in_dbc newSignal_in_dbc value2 {valuenewSignal[2]}")

                #name:
                value_name_np = self.SGNdata.loc[    (self.SGNdata['PG Acronym']==messagename4signal) 
                                                & (self.SGNdata['SPLabel'] == valuenewSignal[1]),
                                                  'SP Label'].values
                print(f"DF name :{value_name_np}")
                print(f"DF type name :{type(value_name_np)}")
                valid_np, value_name_all = np_to_clean_string(value_name_np)
                value_name= value_name_all[:32]
                #start_bit:
                value_start_bit_np = self.SGNdata.loc[    (self.SGNdata['PG Acronym']==messagename4signal) 
                                                & (self.SGNdata['SPLabel'] == valuenewSignal[1]),
                                                  'SP Start Bit'].values
                valid_np, value_start_bit=np_to_clean_string(value_start_bit_np)

                #print(f"newSignal_in_dbc start_bit :{value_start_bit}")
                print(f"newSignal_in_dbc type value_start_bit :{type(value_start_bit)}")
                #print(f"newSignal_in_dbc type start_bit :{type(np.array_str(value_start_bit))}")               
                #print (f"value_start_bit_position :{value_start_bit_position}")
                if valid_np:
                    value_start_bit_position=self.converti_bytepos_in_bitpos(value_start_bit)
                else:
                    #error to log
                    value_start_bit_position =0
                print(f" value_name {value_start_bit_position}")
                    
                
                #size
                value_size_np = self.SGNdata.loc[    (self.SGNdata['PG Acronym']==messagename4signal) 
                                                & (self.SGNdata['SPLabel'] == valuenewSignal[1]),
                                                  'SP Length'].values
                #print(f"value_size :{value_size}")
                valid_np, value_size=np_to_clean_string(value_size_np)
                print(f"value_size_ :\t{value_size}-")
                if valid_np:
                    value_size_inbits = self.converti_lenght_in_bit(value_size)
                else:
                    #error to log
                    value_size_inbits = 0
                print(f"value_size_inbits :\t{value_size_inbits}-")

                #is_little_endian:
                #is_signed

                #unit
                value_unit_np = self.SGNdata.loc[    (self.SGNdata['PG Acronym']==messagename4signal) 
                                                & (self.SGNdata['SPLabel'] == valuenewSignal[1]),
                                                  'Unit'].values
                #print(f"value_Unit :{value_unit}")
                valid_np, value_unit =np_to_clean_string(value_unit_np)
                if not valid_np:
                    #error to log
                    value_unit = ""
                print(f"value_unit :\t{value_unit}-")

                #offset
                value_offset_np = self.SGNdata.loc[    (self.SGNdata['PG Acronym']==messagename4signal) 
                                                & (self.SGNdata['SPLabel'] == valuenewSignal[1]),
                                                  'Offset'].values
                #print(f"value_offset prima:{value_offset}")
                valid_np, value_offset =np_to_clean_string(value_offset_np)
                if valid_np:
                    value_offset_float = self.converti_offset_in_float(value_offset, value_unit)
                else:
                    #error to log
                    value_offset_float = 0.0
                    print(f"value_offset_float \t:{value_offset_float}")

                #factor
                value_factor_np = self.SGNdata.loc[    (self.SGNdata['PG Acronym']==messagename4signal) 
                                                & (self.SGNdata['SPLabel'] == valuenewSignal[1]),
                                                  'Scaling'].values
                #print(f"value_factor :{value_factor}")
                valid_np, value_factor =np_to_clean_string(value_factor_np)
                if valid_np:
                    value_factor_float = self.converti_factor_to_scaling_in_float(value_factor, value_unit)
                else:
                    #error to log
                    value_factor_float = 0.0
                print(f"value_factor_float \t:{value_factor_float}")

                #receivers[] to be ....
                #comment
                value_comment_np = self.SGNdata.loc[    (self.SGNdata['PG Acronym']==messagename4signal) 
                                                & (self.SGNdata['SPLabel'] == valuenewSignal[1]),
                                                  'SP Description'].values
                #print(f"value_Unit :{value_comment[selectedidx]}")
                valid_np, value_comment =np_to_clean_string(value_comment_np)
                if not valid_np:
                    #error to log
                    value_comment = ""
                print(f"value_comment \t:{value_comment}")

                #multiplex=None, 
                #mux_value=None, 
                #is_float=False, 
                #is_ascii=False, 
                #type_label='', 
                #enumeration=None,
                #comments={}, 
                #attributes={}, 
                
                #values={}, 
                value_values_np = self.SGNdata.loc[    (self.SGNdata['PG Acronym']==messagename4signal) 
                                                & (self.SGNdata['SPLabel'] == valuenewSignal[1]),
                                                  'value'].values
                print(f"--------------------------------------------------------------values")
                print(f"value_values numpy :{value_values_np}")
                valid_np, value_values=np_to_clean_string(value_values_np)
                print(f"value_values :{value_values}")
                print(f"valid_np :{valid_np}")
                if valid_np:
                    value_value_dict = self.converti_value_string2discitonary(value_values)
                else:
                    #error to log
                    value_value_dict={}
                print(f"value_values :\t{value_values}-")
                print(f"value_value_dict :\t{value_value_dict}-")
                
                #mux_val_grp=[], 
                #muxer_for_signal=None, 
                #calc_min_for_none=True, 
                #calc_max_for_none=True, 
                #cycle_time=0, 
                #initial_value=Decimal('0'),
                #scale_ranges=[], 
                
                #min=Decimal('0'),  max=Decimal('65535'))
                value_datarange_np = self.SGNdata.loc[    (self.SGNdata['PG Acronym']==messagename4signal) 
                                                & (self.SGNdata['SPLabel'] == valuenewSignal[1]),
                                                  'Data Range'].values
                #print(f"value_datarange :{value_datarange}")
                valid_np, value_datarange=np_to_clean_string(value_datarange_np)
                if valid_np:
                    value_min, value_max = self.converti_in_datarange(value_datarange,value_unit)
                else:
                    #error to log
                    value_min =0 
                    value_max =0
                print(f"value_min :\t{value_min}-")
                print(f"value_max :\t{value_max}-")
                
                
                """
                currentSignal= Signal(
                    name=value_name, 
                    start_bit=value_start_bit_position, 
                    size=value_size_inbits, 
                    is_little_endian=True, 
                    is_signed=False, 
                    offset=value_offset_float #Decimal('0'), 
                    factor=value_factor_float #Decimal('1'), 
                    unit=value_unit, 
                    receivers=[], 
                    comment=None, 
                    multiplex=None, 
                    mux_value=None, 
                    is_float=False, 
                    is_ascii=False, 
                    type_label='', 
                    enumeration=None, 
                    comments={}, 
                    attributes={}, 
                    values={}, 
                    mux_val_grp=[], 
                    muxer_for_signal=None, 
                    calc_min_for_none=True, 
                    calc_max_for_none=True, 
                    cycle_time=0, 
                    initial_value=Decimal('0'), 
                    scale_ranges=[], 
                    min=Decimal('0'), 
                    max=Decimal('65535'))
                """
                currentSignal = Signal(
                    name=value_name, 
                    start_bit=value_start_bit_position, 
                    size=value_size_inbits, 
                    is_little_endian=True, 
                    is_signed=False, 
                    offset=value_offset_float,
                    factor=value_factor_float, 
                    unit=value_unit, 
                    receivers=[], 
                    comment=None, 
                    multiplex=None, 
                    mux_value=None, 
                    is_float=False, 
                    is_ascii=False, 
                    type_label='', 
                    enumeration=None, 
                    comments={}, 
                    attributes={}, 
                    values=value_value_dict, 
                    mux_val_grp=[], 
                    muxer_for_signal=None, 
                    calc_min_for_none=True, 
                    calc_max_for_none=True, 
                    cycle_time=0, 
                    initial_value='0', 
                    scale_ranges=[], 
                    min=value_min, 
                    max=value_max)
                
                dbc_message.add_signal(currentSignal)
             
        # Add the frame to the database
        # remove to avoid frame duplication self.dbnew.add_frame(target_frame)
        self.showSignal_per_message(dbc_message)

    def converti_bytepos_in_bitpos(self,valore):
        """
        Docstring for converti_in_bit_position
        # 
        #posizione nel byte parte da 0, primo byte sono i bit da 0 a 7,

        :param valore: Description
        """
        print(f" converti_bytepos_in_bitpos valore {valore}")
        if "," in valore.lower():
            #numer= byte unita = bit
            numero, unita = valore.split(",")
            print(f"converti_bytepos_in_bitpos type of numero{numero}")
            print(f"converti_bytepos_in_bitpos type of unita{unita}")
        else:
            numero=valore
        if not  isinstance(unita, int ):
            if isinstance(unita, str ) and unita.isdigit() :
                unita = int(unita)
            else:
                unita=0
        if not  isinstance(numero, int ):
            if isinstance(numero, str ) and numero.isdigit():
                numero = int(numero)
            else:
                numero=0
        print(f" byte : {numero} - bit {unita}")
        print(f" tipo : {type(numero)} - {type(unita)}")
        
        return int((numero-1)*8)+(unita-1)

    #not used-tbc
    def converti_in_bit_position(self,valore):
        """
        Docstring for converti_in_bit_position
        # Funzione per convertire in bit la posizione del segnale 'SP Position in PG'
        # in "SPNbitPosition"
        #posizione nel byte parte da 0, primo byte sono i bit da 0 a 7,
        #la posizione dei byte parte da 1, primo byte=1, ultimo byte =8 , per messaggi standard

        :param valore: Description
        """
        if "," in valore.lower():
            #print(f" posizione in da posizione X , a posizione Y  : {valore}")
            numero, unita = valore.split(",")
            valore = numero

        if "-" in valore.lower():
            #print(f" byte interi da - a : {valore}")
            numero, unita = valore.split("-")
            if numero.isdigit():
                numero = int(numero)
            else:
                numero=0
            #unita = int(unita)
            print(f" byte interi da - a : {numero} - {unita}")
            return int((numero-1)*8)
        elif "." in valore.lower():
            #print(f" posizione in byte.bit  : {valore}")
            numero, unita = valore.split(".")
            if numero.isdigit():
                numero = int(numero)
            else:
                numero=0
            if unita.isdigit():
                unita = int(unita)
            else:
                unita=0

            return int(((numero-1)*8 + unita))
        else:
            #print(f" posizione intero singolo byte   : {valore}")
            #numero, unita = valore.split(".")
            if valore.isdigit():
                numero = int(valore)
            else:
                numero=0

            #unita = int(unita)
            return int((numero-1)*8)

    def can_id_to_vector_dbc(self, can_id_hex):
        """
        Docstring for can_id_to_vector_dbc
        
        :param self: Description
        :param can_id_hex: Description
        """
        can_id = int(can_id_hex, 16)
        vector_dbc_id = 0x80000000 | can_id
        return vector_dbc_id
    
    def vector_dbc_to_can_id(self,vector_dbc_id):
        """
        Docstring for vector_dbc_to_can_id
        #convert text CANid string from vector dbc to HEX CAN id0xsourceaddress- works

        :param self: Description
        :param vector_dbc_id: Description
        """
        # Remove the extended frame flag (bit 31)
        print(f"vector_dbc_id{vector_dbc_id}")
        can_id = vector_dbc_id & 0x1FFFFFFF
        return hex(can_id).upper()

    def converti_lenght_in_bit(self, valore):
        """
        Docstring for converti_in_bit
        # ACTION convvert string "X bits" or "X Byte" in bit length
        # from value in "SP length in bits"
        :param self: Description
        :param valore: string length in bits ot byte
        """
        print(f"-converti_lenght_in_bit----------------------------{valore}")
            
        if "varia" in valore.lower():
            #print(f"-----------------------------{valore}")
            return 0
        else:
            numero, unita = valore.split()
            numero = int(numero)
            if unita.lower().startswith("byte"):
                #print(f"converti byte {valore} {numero * 8}")
                return numero * 8
            elif unita.lower().startswith("bit"):
            #print(f"converti bit {valore} {numero}")
                return numero
            else:
                return None  # unità sconosciuta    

    def converti_offset_in_float(self, val_offset, val_unit):
        """
        Docstring for converti_offset_in_float
        ACTION offset to float 
        remove unit
        :param self: Description
        :param val_offset: Description
        :param val_unit: Description
        """
       
        print(f" val_offset {val_offset} {type(val_offset)}")
        print(f" val_unit {val_unit} {type(val_unit)}")
        
        # Remove substring a from b
        cleaned_off_str = val_offset.replace(val_unit, "")
        cleaned_off_str=cleaned_off_str.replace(" ", "")

        # Convert to float
        number = float(cleaned_off_str)
        print(f" ofsett returned {number} {type(number)}")
        return number

    def converti_factor_to_scaling_in_float(self, val_fact, val_unit):
        """
        Docstring for converti_offset_in_float
        ACTION factor to float 
        remove unit, remove "per bit"
        if 0 =0
        remove state ,  remove mapped
        :param self: Description
        :param val_offset: Description
        :param val_unit: Description
        """
        if "state" in val_fact.lower():
            print(f"--state---------------------------{val_fact}")
            return_value=0
        elif "mapped" in val_fact.lower():
            print(f"--mapped---------------------------{val_fact}")
            return_value=0
        elif "per bit" in val_fact.lower():
            print(f"--per bit---------------------------{val_fact}")
            # Remove substring a from b
            cleaned_fac_str = val_fact.replace("per bit", "")
            cleaned_fac_str2 = cleaned_fac_str.replace(val_unit, "")
            cleaned_fac_str2=cleaned_fac_str2.replace(" ", "")

            print(f" val_fact {val_fact} {type(val_fact)}")
            print(f" cleaned_fac_str2 {cleaned_fac_str2} {type(cleaned_fac_str2)}")
            return_value=cleaned_fac_str2
        # Convert to float
        number = float(return_value)
        print(f" ofsett returned {number} {type(number)}")
        return number

    def converti_value_string2discitonary(self, val_value):
        """
        Docstring for converti_value_string2discitonary
        
        :param self: Description
        :param val_value: Description
        """
        result = {}
        for line in val_value.splitlines():
            line = line.strip()
            print(f" converti_value_string2discitonary line {line} {type(line)}")
            if not line:
                continue
            # Split on the first " = "
            if "-" in line:
                line=line.replace("-","=")
            
            left, right = line.split(" = ", 1)
            if "to" in left.lower():
                print(f"--to in range of state ---------------------------{left}")
                first ,last = left.split(" to ", 1)
                value = right.strip()
                key1 = int(first.rstrip().rstrip("bB"), 2)
                key2 = int(last.rstrip().rstrip("bB"), 2)
                result[key1] = value
                result[key2] = value
            else:
                # Remove trailing 'b' from binary token and convert to integer (base 2)
                key = int(left.rstrip().rstrip("bB"), 2)
                value = right.strip()
                print(f" converti_value_string2discitonary key  {key}  value{value}")
                result[key] = value

        print(f"disctionary before back from converti_value_string2discitonary{result}")
        return(result)

    def converti_in_datarange(self,valore,unitvalue):
        """
        Docstring for converti_in_datarange
        # Funzione per convertire in data range in min max 
        # in "min" e "max"
        # rimossi i bit-mapped
        #es: -3276.8to3148.7s min=-3276.8 max=3148.7
        :param valore: Description
        :param unitvalue: Description
        """
        volore_low=valore.lower()
        if "to" not in volore_low:
            #print(f"valore :{valore}")
            return (float(0) ,float(0))
        else:
            #valore_stripped = valore.replace(" ", "")
            valore_stripped_nounit= volore_low.replace(unitvalue.lower(),"")
            #print(f"valore_stripped :{valore_stripped}")
            #print(f"valore_stripped_nounit :{valore_stripped_nounit}")
            min_str, max_str = valore_stripped_nounit.split("to")
            print(f"min_str :{min_str} - mamax_strx :{max_str} ")
            min=  min_str.replace(" ", "")
            max= max_str.replace(" ", "")
            print(f"min :{min} - max  :{max} ")
            print(f"type min :{type(min)} - type max  :{type (max)} ")
            return (float(min) , float(max))
    
    def converti_in_ms(self, valore):
        """
        Docstring for converti_in_ms
        # Funzione per convertire in ms il frame rate 

        :param self: Description
        :param valore: Description
        """
        if "on request" in valore.lower():
            #print(f"-----------------------------{valore}")
            return 0
        else:
            numero, unita = valore.split()
            numero = int(numero)
            if unita.lower().startswith("ms"):
                #print(f"converti byte {valore} {numero * 8}")
                return numero 
            elif unita.lower().startswith("s"):
            #print(f"converti bit {valore} {numero}")
                return numero*1000
            else:
                return None  # unità sconosciuta    

    #copilot function
    def j1939_id_from_fields(priority: int, r: int, dp: int, pf: int, ps: int, sa: int):
        """
        Costruisce l'arbitration ID J1939 a 29 bit dai singoli campi.
        """
        # Validazioni bit-range
        if not (0 <= priority <= 7): raise ValueError("priority deve essere 0..7 (3 bit)")
        if not (0 <= r <= 1):        raise ValueError("r deve essere 0..1 (1 bit)")
        if not (0 <= dp <= 1):       raise ValueError("dp deve essere 0..1 (1 bit)")
        if not (0 <= pf <= 0xFF):    raise ValueError("pf deve essere 0..255 (8 bit)")
        if not (0 <= ps <= 0xFF):    raise ValueError("ps deve essere 0..255 (8 bit)")
        if not (0 <= sa <= 0xFF):    raise ValueError("sa deve essere 0..255 (8 bit)")

        return ((priority & 0x7) << 26) | ((r & 0x1) << 25) | ((dp & 0x1) << 24) | ((pf & 0xFF) << 16) | ((ps & 0xFF) << 8) | (sa & 0xFF)
    
#copilot 
    def j1939_id(priority: int, pgn: int, sa: int, da: int = None, r: int = 0) :
        """
        Costruisce l'arbitration ID J1939 a 29 bit partendo da PGN.
        - Per PDU1 (PF < 240): richiede DA (destination address). PGN deve avere gli ultimi 8 bit = 0.
        - Per PDU2 (PF >= 240): DA non va usata (PS = GE dentro il PGN).
        Parametri:
        priority: 0..7
        pgn:      0..0x3FFFF (18 bit) = (DP << 16) | (PF << 8) | (PS per PDU2, 0 per PDU1)
        sa:       0..255
        da:       0..255 (obbligatorio per PDU1)
        r:        bit riservato (default 0)
        """
        if not (0 <= priority <= 7):
            raise ValueError("priority deve essere tra 0 e 7")
        if not (0 <= pgn <= 0x3FFFF):
            raise ValueError("pgn deve essere tra 0 e 0x3FFFF (18 bit)")
        if not (0 <= sa <= 0xFF):
            raise ValueError("sa deve essere tra 0 e 255 (8 bit)")
        if not (0 <= r <= 1):
            raise ValueError("r deve essere 0 o 1")

        dp = (pgn >> 16) & 0x1
        pf = (pgn >> 8) & 0xFF
        low8 = pgn & 0xFF

        if pf < 240:
            # PDU1: PS = DA, PGN deve avere low8 == 0
            if low8 != 0:
                raise ValueError("Per PDU1 (PF<240) il PGN deve avere gli ultimi 8 bit = 0")
            if da is None:
                raise ValueError("Per PDU1 (PF<240) devi fornire 'da' (destination address)")
            ps = da & 0xFF
        else:
            # PDU2: PS = GE incluso nel PGN
            ps = low8
        returnJ1939 = j1939_id_from_fields(priority, r, dp, pf, ps, sa)
        return returnJ1939


    
    def j1939_canid_from_pgn_SA_prio(self, pgn:int, priority:int, source_address:int):
        """
        Docstring for j1939_canid_from_pgn_SA_prio
        CAN Id from prioritu, PGN and SA
        :param self: Description
        :param pgn: Description
        :type pgn: int
        :param priority: Description
        :type priority: int
        :param source_address: Description
        :type source_address: int
        """
        #print("j1939_canid_from_pgn_SA_prio")
        #print(f" priority {priority}")
        #print(f"type of priority {type(priority)}")
        #print(f" pgn {pgn}")
        #print(f"type of pgn {type(pgn)}")
        #print(f" source_address {source_address}")
        #print(f"type of source_address {type(source_address)}")
        return (priority << 26) | (pgn << 8) | source_address
    
    #CAN Id from prioritu, PGN and SA
    def j1939_can_id(self,priority, pgn, source_address):
        #priotity_int=int(priority)
        print(f" priority {priority}")
        print(f"type of priority {type(priority)}")
        print(f" pgn {pgn}")
        print(f"type of pgn {type(pgn)}")
        print(f" source_address {source_address}")
        print(f"type of source_address {type(source_address)}")
        priority = int(priority, 0)        # '0' base allows "3" or "0x03"
        pgn = int(pgn, 16)
        source_address = int(source_address, 16)

        # Ensure priority is 0-7
        if not (0 <= priority <= 7):
            raise ValueError("Priority must be between 0 and 7")
    
        # CAN ID calculation
        can_id = (priority << 26) | (pgn << 8) | source_address
        print(f"j1939_can_id can_id_ {can_id}")
        return can_id

    def load_can_db(self):
        file_path = filedialog.askopenfilename(filetypes=[("CAN files", "*.dbc")])
        if file_path:
            try:
                dbs = canmatrix.formats.loadp(file_path)
                if isinstance(dbs, dict):
                    self.db = list(dbs.values())[0]
                    print("dbc open as a list")
                else:
                    self.db = dbs
                self.refresh_all_pages()
                #messagebox.showinfo("Success", f"Loaded CAN database from {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load CAN database: {e}")

    def save_can_db(self):
        if self.db:
            file_path = filedialog.asksaveasfilename(defaultextension=".dbc", filetypes=[("DBC files", "*.dbc")])
            if file_path:
                try:
                    canmatrix.formats.dumpp({"": self.db}, file_path, export_type="dbc")
                    #canmatrix.formats.dumpp(self.db, file_path, export_type="dbc")
                    messagebox.showinfo("Success", f"Database saved to {file_path}")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to save CAN database: {e}")


    # update listbox of signal row 4
    # # when called by message selected in message listbox
    # passed value is type self.dbsnew.frames
    def showSignal_per_message(self, CANmsg):
        self.listboxSGN.delete(0, tk.END)
        #target_frame = canmatrix.Frame(name=messagename4signal)
        #print(f" showSignal_per_message type of passed vale  {type(CANmsg)}")
        print(f"----------------->>>>>>>> showSignal_per_message value {CANmsg.name}")
        #print(f" showSignal_per_message CANmsg.name  {CANmsg.name}")
        for signal in CANmsg: 
            print(f" showSignal_per_message  signal  {signal.name}")
            self.listboxSGN.insert(tk.END, signal.name)

    # this function only to show example of csv to manage CAN messaage list
    def showMessageCSVexample(self):
        # Get current working directory
        cwd = os.getcwd()
        #print(f"Current working directory: {cwd}")

        #print("showMessageCSVexample")
        file_name_examples = self.examplecsvfilename #"PGN_LIST-example.csv"
        
        """
        if os.path.exists(file_name_examples):
            print(f"The file '{file_name_examples}' exists in the current directory.")
        else:
            print(f"The file '{file_name_examples}' does NOT exist in the current directory.")
        """

        if file_name_examples:
            try:
                df_examplefile = pd.read_csv(file_name_examples, on_bad_lines='skip', sep=";")
                #print(f" dataframe {df_examplefile.describe}")
            except Exception as e:
                    messagebox.showerror("Error", f"open CSV list of messaged: {e}")
                    #print(f"{e}")
        else:
            print(f"file not found {file_name_examples}")
        
        #open separate windows for example
        detail_win = tk.Toplevel(self)
        detail_win.title(f"CSV Example for CAN message list selection")
        detail_win.geometry("600x500")
        
        # Create a frame for Treeview and scrollbars
        winframe = tk.Frame(detail_win)
        winframe.pack(fill="both", expand=True)
        
        # Create Treeview widget
        #tree = ttk.Treeview(winframe, xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set)
        tree = ttk.Treeview(winframe)
        tree.pack(fill="both", expand=True)
        
        ## Configure scrollbars
        #x_scroll.config(command=tree.xview)
        #y_scroll.config(command=tree.yview)
        #x_scroll.pack(side="bottom", fill="x")
        #y_scroll.pack(side="right", fill="y")

        # Define columns
        tree["columns"] = list(df_examplefile.columns)
        tree["show"] = "headings"

        # Add column headings
        for col in df_examplefile.columns:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor="center")

        # Insert rows
        for _, row in df_examplefile.iterrows():
            tree.insert("", "end", values=list(row))
        
        # Text widget for full content
        text_box = tk.Text(winframe, wrap="word")
        text_box.pack(side="right", fill="both", expand=True)

        # Show full cell content on click
        def on_select(event):
            selected = tree.selection()
            if selected:
                values = tree.item(selected[0], "values")
                text_box.delete("1.0", tk.END)
                text_box.insert(tk.END, "\n".join(str(v) for v in values))

        tree.bind("<<TreeviewSelect>>", on_select)


    
    def display_checkboxes(self) -> None:
        """
        Docstring for display_checkboxes
        display list of message to be selected (via chekbox) and add all selected message in a new list 
        INPUT (global) dataframe DATAFRAMEMSGdata ,
        OUTPUT (global) list check_vars, list of selected message to be added 
        :param self: Description
        """
        def dummyfunction_display_chk():
            #print("display_checkboxes not imple")
            print_selected(self)
        
        def print_selected(self):
            #self.new_Messagein_dbc()
            detail_win.destroy()

        print("display_checkboxes display_checkboxes display_checkboxes display_checkboxes:")        
        detail_win = tk.Toplevel(self.notebook)
        detail_win.title(f"Select required Message to be added in database")
        detail_win.geometry("400x500")
        canvas = tk.Canvas(detail_win)
        scrollbar = ttk.Scrollbar(detail_win, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
            
        # Abilita lo scroll con la rotellina del mouse
        def _on_mousewheel(event):
            widget = event.widget
            # Only act if the widget supports yview (Canvas, Text, etc.)
            if getattr(widget, "yview", None) and widget.winfo_exists():
                # Windows: event.delta is typically ±120 per notch
                widget.yview_scroll(-int(event.delta / 120), "units")
            #canvas_loop.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)  # Windows/macOS
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

  
        # Pulisce i checkbox precedenti
        for widget in scrollable_frame.winfo_children():
            widget.destroy()
        self.check_vars.clear()
        
        #from DF to string1
        for idx, row in self.DATAFRAMEMSGdata.iloc[:, :3].iterrows():
            s = " | ".join(map(str, row.values))  # customize separator if needed
            var = tk.BooleanVar()
            chk = tk.Checkbutton(scrollable_frame, text=str(s), variable=var)
            chk.pack(anchor='w')
            self.check_vars.append((var,s))

        # Pulsante per stampare selezionati
        self.print_button = tk.Button(scrollable_frame, text="Stampa selezionati", command=dummyfunction_display_chk)
        self.print_button.pack(pady=10, side='left')
        self.notebook.wait_window(detail_win)

    
    def display_signals_checkboxes(self):
        """
        Docstring for display_signals_checkboxes
        #display list of signal to add
        #cycle over messages in signals list and open a window per message
        :param self: Description
        """

        def dummyfunction_display_chk_loop():
            print("dummyfunction_display_chk_loop")
            print_selected_loop(self)
          
        def print_selected_loop(self):
            print("Elementi selezionati:")
            for var, value in self.check_loop:
                if var.get():
                    print(value)
            detail_win_loop.destroy()

        # Function to select all
        def select_all():
            for var, _ in self.check_vars_sig:
                var.set(True)
                #var= True

        # Function to select all
        def select_all_loop():
            for var, _ in self.check_loop:
                var.set(True)
                #var= True

        print("display_signals_checkboxes display_signals_checkboxes:")
        #for framename in self.dbnew.frames:
        #    print (framename.name)
        #    print ("-----------------")

        for var, value in self.check_vars:
            if var.get():
                #print(f"messaggi su cui ciclare per aggiungere i segnali :{value}--")
                add_signal_to_this_message=value.split(";")[0].strip()
                #print(f"messaggi su cui ciclare per aggiungere i segnali :{add_signal_to_this_message}--")
                frame_4_signal = self.dbnew.frame_by_name(add_signal_to_this_message)
                #print(f"dddddddddddddddddddd{frame_4_signal.name}")
                #MSGframe = self.dbnew.frames[self.selectedMSG[0]]
                """
                open a topWin for signal selection, filtering signals for the specific message only
                """
                detail_win_loop = tk.Toplevel()
                detail_win_loop.title(f"Select signal for {frame_4_signal.name} Message")
                detail_win_loop.geometry("400x500")
                canvas_loop = tk.Canvas(detail_win_loop)
                scrollbar_loop = ttk.Scrollbar(detail_win_loop, orient="vertical", command=canvas_loop.yview)
                scrollable_frame_loop = ttk.Frame(canvas_loop)
                scrollable_frame_loop.bind(
                    "<Configure>",
                    lambda e: canvas_loop.configure(
                        scrollregion=canvas_loop.bbox("all")
                    )
                )
                canvas_loop.create_window((0, 0), window=scrollable_frame_loop, anchor="nw")
                canvas_loop.configure(yscrollcommand=scrollbar_loop.set)

                # Abilita lo scroll con la rotellina del mouse
                def _on_mousewheel(event):
                    widget = event.widget
                    # Only act if the widget supports yview (Canvas, Text, etc.)
                    if getattr(widget, "yview", None) and widget.winfo_exists():
                        # Windows: event.delta is typically ±120 per notch
                        widget.yview_scroll(-int(event.delta / 120), "units")
                    #canvas_loop.yview_scroll(int(-1 * (event.delta / 120)), "units")
                canvas_loop.bind_all("<MouseWheel>", _on_mousewheel)  # Windows/macOS
                canvas_loop.pack(side="left", fill="both", expand=True)
                scrollbar_loop.pack(side="right", fill="y")

                # Pulisce i checkbox precedenti
                for widget in scrollable_frame_loop.winfo_children():
                    widget.destroy()
                ## clead a list of check_loop 
                self.check_loop.clear()
                data= self.SGNdata.loc[ self.SGNdata['PG Acronym']==add_signal_to_this_message, ['PG Acronym','SPLabel','SPN']]
                print(data)
                print(f"shape of  .data {data.shape}")
                for  value in data.values:
                    print(f"SIGNALS  - value{value}")
                    
                    var = tk.BooleanVar()
                    chk = tk.Checkbutton(scrollable_frame_loop, text=str(value), variable=var)
                    chk.pack(anchor='w')
                    self.check_loop.append((var, value))
                # Pulsante per stampare selezionati
                print_button_loop = tk.Button(scrollable_frame_loop, text="Inserisci selezionati", command=dummyfunction_display_chk_loop)
                print_button_loop.pack(pady=10, side='left')
                selectall_button_loop = tk.Button(scrollable_frame_loop, text="Select all", command=select_all_loop)
                selectall_button_loop.pack(pady=10, side='left')


    
    ### display_single_signal_checkboxes single signal
    #   input message name
    #   output list of signals  in check_vars_sig
    #   data: use of SGNdata (pandas df) created be load_signal_csv function, SGDdata is global value
    #   action1 select signals though checkbox window
    #   action2 add signals in dbnew (canmatrix database sturcture, shall be already open)
    #           use of self.newSignals_dbc based on newMessagein_dbc global function
    def display_single_signal_checkboxes(self, messagename):
        # Function to select all
        def select_all_loop():
            for var, _ in self.check_vars_sig:
                var.set(True)
                ##var= True

        # Function to deselect all
        def deselect_all_loop():
            for var, _ in self.check_vars_sig:
                var.set(False)
                ##var= True
        
        def OK_signals_seleted():
            print("DSSC OK_signals_seleted")
            self.newSignal_in_dbc(messagename)
            detail_win_loop.destroy()
        
        #clean support variable
        self.check_vars_sig.clear()

        print(f"DSSC display_single_signal_checkboxes : input -{messagename}-")
        detail_win_loop = tk.Toplevel(self.notebook)
        detail_win_loop.title(f"Select signal for {messagename} Message")
        detail_win_loop.geometry("400x500")
        canvas_loop = tk.Canvas(detail_win_loop)
        scrollbar_loop = ttk.Scrollbar(detail_win_loop, orient="vertical", command=canvas_loop.yview)
        scrollable_frame_loop = ttk.Frame(canvas_loop)
        scrollable_frame_loop.bind(
            "<Configure>",
            lambda e: canvas_loop.configure(
                scrollregion=canvas_loop.bbox("all")
            )
        )
        canvas_loop.create_window((0, 0), window=scrollable_frame_loop, anchor="nw")
        canvas_loop.configure(yscrollcommand=scrollbar_loop.set)            # Abilita lo scroll con la rotellina del mouse
        def _on_mousewheel(event):
            widget = event.widget
            # Only act if the widget supports yview (Canvas, Text, etc.)
            if getattr(widget, "yview", None) and widget.winfo_exists():
                # Windows: event.delta is typically ±120 per notch
                widget.yview_scroll(-int(event.delta / 120), "units")

            #canvas_loop.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas_loop.bind_all("<MouseWheel>", _on_mousewheel)  # Windows/macOS
        canvas_loop.pack(side="left", fill="both", expand=True)
        scrollbar_loop.pack(side="right", fill="y")
        data= self.SGNdata.loc[ self.SGNdata['PG Acronym']==messagename, ['PG Acronym','SPLabel','SPN']]
        for  value in data.values:
            print(f"SIGNALS  - value{value}")
            var = tk.BooleanVar()
            chk = tk.Checkbutton(scrollable_frame_loop, text=str(value), variable=var)
            chk.pack(anchor='w')
            self.check_vars_sig.append((var, value))
        print_button_loop = tk.Button(scrollable_frame_loop, text="Inserisci selezionati", command=OK_signals_seleted)
        print_button_loop.pack(pady=10, side='left')
        selectall_button_loop = tk.Button(scrollable_frame_loop, text="Select all", command=select_all_loop)
        selectall_button_loop.pack(pady=10, side='left')
        deselectall_button_loop = tk.Button(scrollable_frame_loop, text="Deselect all", command=deselect_all_loop)
        deselectall_button_loop.pack(pady=10, side='left')

        #wait for
        self.notebook.wait_window(detail_win_loop)

    
    def load_signal_csv(self):
        """
        Docstring for load_signal_csv
        Load from csv file: Signals list
        :param self: Description
        """
        #if msg csv open, open also signal csv file
       
        if self.dbnew:
            print("load_signal_csv")
            signal_csv_file_path = filedialog.askopenfilename( title="Selec CSV file with Signals list",filetypes=[("Signal CSV files", "*.csv")])
            if signal_csv_file_path:
                try:
                    self.SGNdata = pd.read_csv(signal_csv_file_path, on_bad_lines='warn', sep=";")
                    self.label_info4.config(text=os.path.basename(signal_csv_file_path))
                    #call function that cycle over all messages in signal dataframe per message name 
                    #self.messages4signal_in_dbc("none")
                    #self.display_single_signal_checkboxes("TC1")
                    
                except Exception as e:
                    messagebox.showerror("Error", f"open CSV list of messaged: {e}")
                    print(f"{e}")
        else:
            messagebox.showinfo("Information", "Before open a dbc project, \n please open a .dbc file")
            print(f"before open a dbc project, \n please open a .dbc file")


    def load_csv(self):
        """
        Docstring for load_csv
        load message from CSV file:
        #DATA: dataframe created: 1 no splitted(MSGdata)  and  1splitted (;) (DATAFRAMEMSGdata) 
        #ACTION: first open list of message from csv, add to dataframes 
            used data type: pandas dataframe MSGdata, DATAFRAMEMSGdata for messages
        ACTION: call display_checkboxes:  display list of message to be selected (via chekbox) and add all selected message in a new list
        ACTION: call 
        ACTION: call defineECUTX_selected_MSG( "non2")
        ACTION: call new_Messagein_dbc()
        ACTION: call load_signal_csv()
        ACTION: call addSignal4selected_MSG("none")
        :param self: Description
        """
        print(f"load_csv  ")
        if self.dbnew:
            message_csv_file_path = filedialog.askopenfilename(filetypes=[("Message CSV files", "*.csv")])
            if message_csv_file_path:
                try:
                    #not anymnore used
                    self.MSGdata = pd.read_csv(message_csv_file_path, on_bad_lines='warn', sep="^")
                    self.DATAFRAMEMSGdata = pd.read_csv(message_csv_file_path, on_bad_lines='warn', sep=";")
                   #LABEL for dbs raed or empty 
                    self.label_info3.config(text=os.path.basename(message_csv_file_path))
                    self.display_checkboxes()
                except Exception as e:
                    messagebox.showerror("Error", f"open CSV list of messaged: {e}")
                    print(f"{e}")
                print(f"load_csv call  ")
                
                print(f"load_csv prima della rimozione da check_vars  ")
                for selectedidx, (var, value) in enumerate(self.check_vars):
                    if var.get():
                        print(f"LIST of selected message {value}")

                self.defineECUTX_selected_MSG( "non2")

                print(f"load_csv DOPO della rimozione da check_vars  ")
                for selectedidx, (var, value) in enumerate(self.check_vars):
                    if var.get():
                        print(f"LIST of selected message {value}")
                
                
                self.new_Messagein_dbc()
                self.load_signal_csv()
                self.addSignal4selected_MSG("none")
                
        else:
            print("")
            messagebox.showinfo("Information", "Before open a dbc project, \n please open a .dbc file")
            print(f"before open a dbc project, \n please open a .dbc file")
    
        ##end of scrollable win for message selection from CSV

    def refresh_ECUlist_newmatrix(self):
        #listbox = getattr(self, f"{page_type}_listbox")
        self.listboxECU.delete(0, tk.END)
        if self.dbnew:
            for ecu in self.dbnew.ecus:
                #if filtro.lower() in ecu.name.lower():
                self.listboxECU.insert(tk.END, ecu.name)

    def refresh_MSGlist_newmatrix(self, filtro=""):
        #listbox = getattr(self, f"{page_type}_listbox")
        print (f"refresh_MSGlist_newmatrix")
        self.listboxMSG.delete(0, tk.END)
        #print (f"qua1")
        if self.dbnew:
            #print (f"qua2")
            for message in self.dbnew.frames:
                #print (f"qua3")
                #if filtro.lower() in ecu.name.lower():
                self.listboxMSG.insert(tk.END, message.name)

    def refresh_MSGlist_newmatrix_f(self, filtro=""):
        #listbox = getattr(self, f"{page_type}_listbox")
        #print (f"filtrooooooo: {filtro}")
        self.listboxMSG.delete(0, tk.END)
        if self.dbnew:
            for message in self.dbnew.frames:
                label = f"{message.name} (ID: {message.arbitration_id.id})"
                #print (f"label: {label}")
                if filtro.lower() in label.lower():
                    #print (f"filtro.lower(): {filtro.lower()}")
                    self.listboxMSG.insert(tk.END, message.name)
    
    def refresh_MSGlist_newmatrix_double(self, event):
        selectedECU = self.listboxECU.curselection()
        self.ECUname_text.delete(0, tk.END)
        self.ECUsourceaddress_text.delete(0, tk.END)
        self.ECUcomm_text2.delete(0, tk.END)
        self.listboxMSG.delete(0, tk.END)

        #print (f"selectedECU: {selectedECU}")
        if selectedECU and self.dbnew:
            value = self.listboxECU.get(selectedECU[0])
            if value:
                print (f"refresh_MSGlist_newmatrix_double value: {value}")
                for message in self.dbnew.frames:
                    label = f"{message.name} (TX: {message.transmitters})"
                    #print (f"label: {label}")
                    if value.lower() in label.lower():
                        #print (f"filtro.lower(): {value} - {label} ")
                        self.listboxMSG.insert(tk.END, message.name)
                # Find the ECU object
                ecu = next((e for e in self.dbnew.ecus if e.name == value), None)
                #print(f"namer {ecu.name}")
                #print(f"ecu.attributes {ecu.attributes}")
                #print(f"ecu.attributes.get(NmStationAddress) {ecu.attributes.get("NmStationAddress")}")
                #print(f"comment  {ecu.comment}")
                self.ECUname_text.insert(0,ecu.name)
                self.ECUsourceaddress_text.insert(0,ecu.attributes.get("NmStationAddress"))
                if ecu.comment: self.ECUcomm_text2.insert(0,ecu.comment)
            
    #add comment descr
    def refresh_SGNtextbox_single(self, event):
        selectedSGN = self.listboxSGN.curselection  ()  
        #print (f"refresh_SGNtextbox_single : {selectedSGN}")    
        #print (f"refresh_SGNtextbox_single  message nem from textbo x: {self.MSGname_text.get() }") 
        MSGname_local= self.MSGname_text.get()      
        #self.dbnew.frames[self.selectedMSG[0]].name = self.MSGname_text.get()      

        if selectedSGN and self.dbnew:      
            #print (f"refresh_SGNtextbox_single: TYPE elf.selectedSGN {type(selectedSGN)}")  
            #print (f"refresh_SGNtextbox_single:  elf.selectedSGN {selectedSGN[0]}")    
            value = self.listboxSGN.get(selectedSGN[0])     
            #print(f"  refresh_SGNtextbox_single value   {value}  ")     
        else:       
            print("refresh_SGNtextbox_single NO signal selceted DDDDD")       

        for message in self.dbnew.frames:       
            label = f"{message.name} "      
            #print (f"label: {label}")      
            if MSGname_local.lower() in label.lower(): 
                for signal in message.signals:      
                    if signal.name.lower() in  value.lower():       
                        print(f"  Signal: {signal.name}")       
                            # Print all signal parameters   
                        print(f"    Start bit: {signal.start_bit}")     
                        print(f"    Length: {signal.size}")     
                        """
                        if signal.byte_order:        
                            print(f"    Byte order: {signal.byte_order}")  
                        else:       
                            print(f"    NO Byte order") 
                        """     
                        print(f"    Value type: {signal.is_signed}")        
                        print(f"    Factor: {signal.factor}")       
                        print(f"    Offset: {signal.offset}")  
                        print(f"    Min: {signal.min}") 
                        print(f"    Max: {signal.max}") 
                        print(f"    Unit: {signal.unit}")       
                        print(f"    Multiplex: {signal.multiplex}")     
                        print(f"    Receivers: {signal.receivers}")     

                        self.SGNname_text.delete(0,tk.END)  
                        self.SGNname_text.insert(0,signal.name) 
                                             
                        self.SGNSB_text.delete(0,tk.END) 
                        self.SGNSB_text.insert(0,signal.start_bit) 

                        self.SGNsize_text.delete(0,tk.END)         
                        self.SGNsize_text.insert(0,signal.size)
                         
                        #byte_order
                        
                        #Value Type
                        self.SGNVT_text.delete(0,tk.END)
                        self.SGNVT_text.insert(0,signal.is_signed) 

                        self.SGNfac_text.delete(0,tk.END)
                        self.SGNfac_text.insert(0,signal.factor) 

                        self.SGNoff_text.delete(0,tk.END) 
                        self.SGNoff_text.insert(0,signal.offset) 

                        self.SGNmin_text.delete(0,tk.END) 
                        self.SGNmin_text.insert(0,signal.min) 

                        self.SGNmax_text.delete(0,tk.END) 
                        self.SGNmax_text.insert(0,signal.max) 

                        self.SGNunit_text.delete(0,tk.END)
                        self.SGNunit_text.insert(0,signal.unit) 
                        
                        self.SGNmux_text.delete(0,tk.END)   
                        if signal.multiplex:
                            self.SGNmux_text.insert(0,signal.multiplex) 
                        else:
                            self.SGNmux_text.insert(0,"None") 


                        self.SGNrx_text.delete(0,tk.END) 
                        self.SGNrx_text.insert(0,signal.receivers) 

        #for signal in self.dbnew.frames.signals:
        #    label = f"{signal.name} "
            #print (f"label: {label}")
            #if value.lower() in label.lower():
            #    print("")


    ## function refresh_MSGtextbox_single
    
    # ACTION aggiorna list of meessage
    def refresh_MSGtextbox_single(self, event):
        """
        Docstring for refresh_MSGtextbox_single
        #INPUT connected to self.listboxMSG.bind('<Button-1>', self.refresh_MSGtextbox_single)
        #INPUT (global) dbc database from dbnew
        # ACTION message text box information update from dbc
        :param self: Description
        :param event: Description
        """
        self.selectedMSG = self.listboxMSG.curselection()
        #print (f"selectedECU: {selectedECU}")
        if self.selectedMSG and self.dbnew:
            value = self.listboxMSG.get(self.selectedMSG[0])
            print(f" refresh_MSGtextbox_single message name:  {value}    da selezione listbox")
            MSGframe = self.dbnew.frame_by_name(value)
            print(f" refresh_MSGtextbox_single message name:  {MSGframe.name}    da DBNEW - dovrebbe essere vuoto")
            #clear all textbox MSG and SGN
            self.clean_MSGtextbox_nemmatrix()
            self.clean_SGNtextbox_nemmatrix()
            #fill MSG textbox with message data from dbnew
 
            self.MSGname_text.insert(0,MSGframe.name)
            self.MSGRX_text.insert(0,MSGframe.receivers)
            self.MSGTX_text.insert(0,MSGframe.transmitters)
            self.MSGSA_text.insert(0,MSGframe.arbitration_id.id)
            #self.MSGESA_read_label=f"0x{MSGframe.arbitration_id.id:X}"
            CANID_hex_str= f"0x{MSGframe.arbitration_id.id:X}"
            self.MSGESA_read_label.config(text=CANID_hex_str) 
            self.MSGDLG_text.insert(0,MSGframe.size)
            self.MSGrate_text.insert(0,MSGframe.cycle_time)
            self.MSGcomment_text.insert(0,MSGframe.comment)
            self.showSignal_per_message(MSGframe)
            
                            

    #connected to self.listboxMSG.bind('<Button-1>', self.refresh_MSGtextbox_single)
    #update text box for message type
    #create list of signal
    def refresh_MSGtextbox_and_Signal_single(self, event):
        self.selectedMSG = self.listboxMSG.curselection()
        #print (f"selectedECU: {selectedECU}")
        if self.selectedMSG and self.dbnew:
            value = self.listboxMSG.get(self.selectedMSG[0])
            #dal dataframe pandas self.MSGdata caricoato da ultimo csv (lista messaggi)
            # recuperare la proposta di SA campo 9 e copiaral nella lebel per il messaggio selezionato
            #print(f" head od df with csv list of essages {self.DATAFRAMEMSGdata.head() }")
            #print(f" value should be name of selectd message {value}    segue lista colonne")
            #print(self.DATAFRAMEMSGdata.columns)
            try: 
                filtroSA = self.DATAFRAMEMSGdata.loc[self.DATAFRAMEMSGdata['PG Acronym'] == value, 'PGN_SA']
                if not filtroSA.empty:
                    SA_daCSV = filtroSA.iloc[0]
                    #print(" not {SA_daCSV}")
                else:
                    SA_daCSV = "not available"
                    #print(" set to not available: {SA_daCSV}")
            except Exception as e:
                #messagebox.showerror("Error", f"DATAFRAAME not ready: {e}")
                print(f"DATAFRAAME not ready: {e}")
  
            #print (f"value: {value}")
            self.MSGname_text.delete(0,tk.END)
            for message in self.dbnew.frames:
                label = f"{message.name} "
                #print (f"label: {label}")
                if value.lower() in label.lower():
                    self.MSGname_text.insert(0,value)
                    self.MSGRX_text.delete(0,tk.END)
                    self.MSGRX_text.insert(0,"not implemented")
                    self.MSGTX_text.delete(0,tk.END)
                    self.MSGTX_text.insert(0,message.transmitters)
                    ####  SA from csv 
                    self.MSGECU_TX_read_label.config(text=SA_daCSV)
                    self.MSGSA_text.delete(0,tk.END)
                    hes_SA = self.vector_dbc_to_can_id(int(message.arbitration_id.id))
                    self.MSGSA_text.insert(0,hes_SA)
                    #self.MSGESA_read_label=f"0x{message.arbitration_id.id:X}"
                    self.MSGDLG_text.delete(0,tk.END)
                    self.MSGDLG_text.insert(0,message.size)
                    self.MSGcomment_text.delete(0,tk.END)
                    self.MSGcomment_text.insert(0,message.comment)
            #add code for update list of signal in listboc row 3 (signal)



    def confirm_update_MSG_in_dbc(self, title: str, messagename: str, on_ok=None, on_deny=None):
        """
        ACTION:
        INPUT: 
        CALL: 
        OUTPUT:
        """    
        def on_ok():
            print("confirm_update_MSG_in_dbc:on_ok function User pressed OK!")
            #add as new message
            self.write_MSG_param_indbc( MSGframe2update.name, 
                                       in_arbitration_id_id=CANid_int, 
                                       in_arbitration_id_extended=True,
                                       in_cycle_time=MSGframe2updatecycle_time,  
                                       in_size=MSGframe2updatesize, 
                                       in_comment=MSGframe2updatecomment ,
                                       in_receivers=MSGframe2updatereceivers ,
                                       in_transmitters=MSGframe2updatetransmitters,
                                       in_is_fd=None)

            #endof on_ok
        print("confirm_update_MSG_in_dbc")
        #data from dbc
        MSGframe2update = self.dbnew.frame_by_name(messagename)
        
        #data from textbox
        MSGframe2updatename = str(self.MSGname_text.get())
        MSGframe2updatereceivers= self.MSGRX_text.get().split()
        MSGframe2updatetransmitters= self.MSGTX_text.get().split()
        MSGframe2updatearbitration_id_id = int(self.MSGSA_text.get())
        MSGframe2updatesize = int(self.MSGDLG_text.get())
        MSGframe2updatecycle_time= int(self.MSGrate_text.get())
        MSGframe2updatecomment= str(self.MSGcomment_text.get())
        #MSGframe2updatearbitration_id.extended
        #MSGframe2updateis_fd
        #MSGframe2updateis_J1939

        CANid=self.vector_dbc_to_can_id(int(MSGframe2updatearbitration_id_id))
        CANid_int= int(CANid, 16)
        CANid2=self.vector_dbc_to_can_id(int(MSGframe2update.arbitration_id.id))

        #check if CANID in textbox already predeente in dbc
        arb_obj = canmatrix.ArbitrationId(id=CANid_int, extended=True)
        framecheck = self.dbnew.frame_by_id(arb_obj)
        updateproceed=False
        updateIDyes=False
        if framecheck == None:
            print("OK; ID non presente")
            updateproceed=True #ok to update, change CANID, not used no CAN ID interference
            #updateIDyes=True
        elif framecheck != None and framecheck.name==messagename:
            print("stesso nome , stesso ID ")
            #updateproceed=True #ok to update, 
            updateIDyes=True #OK to update, NO change CANID, 
        else:
            updateproceed=False
            updateIDyes=False

        if updateproceed or updateIDyes:
            if updateproceed:
                messagebox.showinfo("INFO" , f"CAN Id will be changed! \t Please check consistency with transmitter ECU!\n New CAN ID {CANid_int}-{CANid}, configured transmitter ECU  {MSGframe2updatetransmitters}")
            messageTXT = (f" modifica del messaggio {MSGframe2update.name} \n" 
                f" Parameter   FROM \t TO\n"
                f"Rate\t {MSGframe2update.cycle_time} \t with {MSGframe2updatecycle_time} \n"
                f"Size\t {MSGframe2update.size} \t with {MSGframe2updatesize} \n"
                f"CANid\t {MSGframe2update.arbitration_id.id} \t with {MSGframe2updatearbitration_id_id} \n"
                f" hex value {CANid2} \t with  {CANid} \n"
                f"TX\t {MSGframe2update.transmitters} with {MSGframe2updatetransmitters} \n"
                f"RX\t {MSGframe2update.receivers} with {MSGframe2updatereceivers} \n"
                f"Comm.\t {MSGframe2update.comment} with {MSGframe2updatecomment} \n"
                )
        
            try:
                if messagebox.askokcancel(title=title, message=messageTXT, icon=messagebox.WARNING):
                    print("confirm_update_MSG_in_dbc: call on_ok")
                    on_ok()
                elif on_deny:
                    print("confirm_update_MSG_in_dbc: call on_deny")
                    on_deny()
            finally:
                print("finto")
        else:
            #ID alredy present
            messagebox.showinfo("Error" , f"Other message with same CAN ID! {framecheck.name}")
            print("ID GIA' presente")
            print(f"before framecheck framecheck.nmae {framecheck.name}")
            print(f"before framecheck framecheck.id {framecheck.arbitration_id.id}")
 
        # Usage:
        #confirm("Confirm Action", "Proceed with the operation?", on_ok=lambda: print("OK!"))

    
    def update_MSG_in_dbc(self):
        """
        # update_MSGconnected to Button(frameMSG4a, text="MSG -> dbc", command=self.update_MSG_in_dbc).pack(fill='x', padx=5)
        ACTION: update dbc message info as per data in textbox
        INPUT: global, selected messsage in message listbox
        CALL: confirm_update_MSG_in_dbc
        """

        #get selected message form list: selectedMSG = self.listboxMSG.curselection()
        MSGselected = self.listboxMSG.get(self.selectedMSG[0])
        #update only if no change in MSG  name
        if  MSGselected is None or MSGselected != self.MSGname_text.get():
            print("non puoi cambiare nome del messaggio.")
            messagebox.showinfo("INFO", "You CANNOT change the message NAME! \n Try with Duplicate message" )
        else:
            self.confirm_update_MSG_in_dbc("Update existing message",MSGselected)

    def confirm_duplicate_MSG_in_dbc(self, title: str, messagename: str, on_ok=None, on_deny=None) -> None:
        """
        ACTION:
        INPUT: 
        CALL: 
        OUTPUT:
        """    
        def on_ok():
            print("User pressed OK! in on_ok function - duplicate message")
            # --- deep copy the frame ---
            new_frame = copy.deepcopy(MSGdbc2source)
            new_frame.name=MSGname2dest
            new_frame.arbitration_id.id=int(MSGPGN2dest)
            self.dbnew.add_frame(new_frame)

            #delete message
            #self.dbnew.frames.remove(MSGframe2update)
            #self.get_or_create_frame(MSGframe2updatename)
            #endof on_ok
        print("Uconfirm_duplicate_MSG_in_dbc")
        #select source message
        MSGdbc2source = self.dbnew.frames[self.selectedMSG[0]]
        MSGname2source = self.dbnew.frames[self.selectedMSG[0]].name
        MSGname2dest = str(self.MSGname_text.get())
        MSGPGN2dest = str(self.MSGSA_text.get())

        #da vector can id a 0xsourceaddress- works
        CANid=self.vector_dbc_to_can_id(int(MSGPGN2dest))
        CANid2=self.vector_dbc_to_can_id(int(MSGdbc2source.arbitration_id.id))
        
        messageTXT= (f" create a copy of message {MSGdbc2source.name} \n" 
                f" new name {self.MSGname_text.get()} instead of  {MSGdbc2source.name} \n"
                f" new PGN {MSGPGN2dest } instead of {MSGdbc2source.arbitration_id.id} \n"
                f" CONVERTED PGN from dbc {CANid2} and from textbox {CANid} \n"
                )
        print("QUAxxx")
        try:
            if messagebox.askokcancel(title=title, message=messageTXT, icon=messagebox.WARNING):
                on_ok()
                print("QUAxx1")
            elif on_deny:
                print("QUAxx2")
                on_deny()
        finally:
            print("finto")
        # Usage:
        #confirm("Confirm Action", "Proceed with the operation?", on_ok=lambda: print("OK!"))


    # update_MSGconnected to Button(frameMSG4a, text="MSG -> dbc", command=self.update_MSG_in_dbc).pack(fill='x', padx=5)
    def duplicate_MSG_in_dbc(self):
        """
        ACTION:duplicate dbc message, it need change of NAME and SOURCE address 
        INPUT: global, selected messsage in message listbox
        CALL: xxx
        """
        print("duplicate dbc message")
       
        #get selected message form list: selectedMSG = self.listboxMSG.curselection(), note sleceted MSG list is view of dbc
        MSGselected = self.listboxMSG.get(self.selectedMSG[0])
        MSGframe2duplicate = self.dbnew.frames[self.selectedMSG[0]]
        print(f"messaggio. selezionato{type(MSGselected)}")
        print(f" messaggio. nuovo nome {type(self.MSGname_text.get())}")
        print(f" messaggio. in dbc nome {type(MSGframe2duplicate.name)}")
        print(f" PGN. nuovo  {type(self.MSGSA_text.get())}")
        print(f" PGN. in dbc  {type(MSGframe2duplicate.arbitration_id.id)}")
        #update only if no change in MSG  name

        if MSGselected == self.MSGname_text.get() or int(self.MSGSA_text.get()) == MSGframe2duplicate.arbitration_id.id:
                print("devi cambiare il nome e CANid.")
                messagebox.showinfo("INFO", "You shall change name and CANid!" )

        else:
            print("duplica messaggio.")
            self.confirm_duplicate_MSG_in_dbc("prova",MSGselected)
            self.refresh_MSGlist_newmatrix()
            self.clean_SGNtextbox_nemmatrix()

    def confirm_delete_MSG_from_dbc(self, title: str, messagename: str, on_ok=None, on_deny=None) -> None:
        """
        ACTION:
        INPUT: 
        CALL: 
        OUTPUT:
            # Usage:
            #confirm("Confirm Action", "Proceed with the operation?", on_ok=lambda: print("OK!"))
        """    
        def on_ok():
            print("User pressed OK! in on_ok function - delete message")
            self.dbnew.frames.remove(MSGdbc2delete)
            self.refresh_MSGlist_newmatrix()
            self.clean_SGNtextbox_nemmatrix()
           
            #endof on_ok
        print("confirm_delete_MSG_from_dbc")
        #select source message
        MSGdbc2delete = self.dbnew.frame_by_name(messagename)
        
        #da vector can id a 0xsourceaddress- works
        CANid2=self.vector_dbc_to_can_id(int(MSGdbc2delete.arbitration_id.id))
        
        messageTXT= (f" DELETE this message {MSGdbc2delete.name} \n" 
                f" CAN ID {MSGdbc2delete.arbitration_id.id}  \n"
                f" CONVERTED PGN from dbc {CANid2} \n"
                f" Please, confirm!  \n"
                )
        try:
            if messagebox.askokcancel(title=title, message=messageTXT, icon=messagebox.WARNING):
                on_ok()
                returnvalue=True
            elif on_deny:
                on_deny()
                returnvalue=False
        finally:
            print("delete complete!")
        return returnvalue
        


    def delete_MSG_from_dbc(self):
        """
        Docstring for delete_MSG_from_dbc
        ACTION check if message exist and call "confim ...." for win pop up.
            pass a string message name
        INPUT selected message name form message listbox
        :param self: Description
        """
        print("delete_MSG_from_dbc")
        #get selected message form list: selectedMSG = self.listboxMSG.curselection(), note sleceted MSG list is view of dbc
        MSGselected = self.listboxMSG.get(self.selectedMSG[0])
        print(f"self.selectedMSG[0] -{self.selectedMSG[0]}- ")
        print(f"self.listboxMSG.get(self.selectedMSG[0]) -{MSGselected}- ")
        #MSGframe2delete = self.dbnew.frames[self.selectedMSG[0]]
        MSGframe2delete=self.dbnew.frame_by_name(MSGselected)
        print(f"selezionato -{MSGselected}- ")
        self.selectedMSG[0]
        print(f"trovato in dbc {MSGframe2delete.name}")
        if MSGframe2delete == None :
            print("Messaggio non esiste, non puoi cancellarlo.")
            messagebox.showinfo("INFO, something wrong!", "You CANNOT delete a message does not exist!" )
        else:
            print("cancella messaggio.")
            self.confirm_delete_MSG_from_dbc("Delete message",MSGselected)


    def refresh_SGNlist_newmatrix(self):
        #listbox = getattr(self, f"{page_type}_listbox")
        self.listboxSGN.delete(0, tk.END)
        if self.dbnew:
            for ecu in self.dbnew.ecus:
                #if filtro.lower() in ecu.name.lower():
                self.listboxSGN.insert(tk.END, ecu.name)


    def add_new_ecu_in_dbc_ext(self, newECU, newSA, commentECU):
        print(f" ---------- {newECU}")
        ecu_dummy = canmatrix.canmatrix.Ecu("ECUdummy")
        ecu_dummy.name = newECU
        ecu_dummy.comment = commentECU
        ecu_dummy.add_attribute("NmStationAddress",newSA )
        
        ecu_to_adding = next((ecu for ecu in self.dbnew.ecus if ecu.name == newECU), None)
        print(f"add_new_ecu_in_dbc_ext : chek presence {ecu_to_adding}")

        if self.dbnew and not ecu_to_adding:
            self.dbnew.ecus.append(ecu_dummy)
            self.refresh_ECUlist_newmatrix()
            self.newECUname_text.delete(0,tk.END)
            self.newECUsourceaddress_text.delete(0,tk.END)
            self.newECUcomm_text2.delete(0,tk.END)
        
            
    def remove_ecu_dbc_ext(self, newECU):
        #print(f" ---------- {newECU}")
        
        # Find ECU object
        ecu_to_remove = next((ecu for ecu in self.dbnew.ecus if ecu.name == newECU), None)

        if ecu_to_remove:
            self.dbnew.ecus.remove(ecu_to_remove)
            print(f"Removed ECU from dbc: {ecu_to_remove.name}")
            self.refresh_ECUlist_newmatrix()
        else:
            print(f"ECU from selection'{newECU}' not found")

    def save_new_dbc(self):
        if self.dbnew:
            file_path = filedialog.asksaveasfilename(defaultextension=".dbc", filetypes=[("DBC files", "*.dbc")])
            if file_path:
                try:
                    canmatrix.formats.dumpp({"": self.dbnew}, file_path, export_type="dbc")
                    #canmatrix.formats.dumpp(self.db, file_path, export_type="dbc")
                    messagebox.showinfo("Success", f"Database saved to {file_path}")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to save CAN database: {e}")

    #used in TAB win "New Matrix"
    """LOAD dbc in "newmatrix" window frame"""
    def open_new_dbc(self):
        file_path = filedialog.askopenfilename(filetypes=[("CAN files", "*.dbc")])
        if file_path:
            try:
                dbsnew = canmatrix.formats.loadp(file_path)
                if isinstance(dbsnew, dict):
                    self.dbnew = list(dbsnew.values())[0]
                    print("dbsnew open as a list")
                else:
                    self.dbnew = dbsnew
                #self.refresh_all_pages() 
                #todo -- refresh only new matrix 
                self.refresh_ECUlist_newmatrix()
                self.refresh_MSGlist_newmatrix_f()
                self.label_info1.config(text= os.path.basename(file_path))
                #messagebox.showinfo("Success", f"Loaded CAN database from {file_path}")
                """
                target_frame = self.dbnew.frame_by_name("HOURS_01")
                print("INIZIO class feature 1 for frame")
                self.print_class_feature(self.dbnew.frames)
                #self.print_class_feature(target_frame)
                print("INIZIO class feature 2 for frame")
                self.print_class_feature2(self.dbnew.frames)
                #self.print_class_feature2(target_frame)
                for sig in target_frame.signals:
                    print (f"a-{sig}")
                """
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load CAN database: {e}")


    #used in TAB win "Message MGMT"
    def display_dataframe(self, df=None):
        if df is None:
            df = self.df

        # Clear previous content
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = list(df.columns)
        self.tree["show"] = "headings"

        # Add column headings
        for col in df.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor="w")

        # Add rows
        for index, row in df.iterrows():
            self.tree.insert("", "end", iid=str(index), values=list(row))
            
    #used in TAB win "Message MGMT"
    def insert_selected_msg(self):
        selected_items = self.tree.selection()
        if not selected_items:
            print("No rows selected.")
            return

    #used in TAB win "Message MGMT"        
    def print_selected_rows(self):
        selected_items = self.tree.selection()
        if not selected_items:
            print("No rows selected.")
            return
        
        selected_data = self.df.loc[[int(iid) for iid in selected_items]]
        print("Selected Rows:")
        print(selected_data)
        print(type(selected_data))

    #used in TAB win "Message MGMT"
    def apply_filter(self):
        col = self.filter_column.get().strip()
        val = self.filter_value.get().strip()

        if col not in self.df.columns:
            print(f"Column '{col}' not found in DataFrame.")
            return

        # Filter the DataFrame
        filtered_df = self.df[self.df[col].astype(str).str.contains(val, case=False, na=False)]
        self.display_dataframe(filtered_df)

    #used in TAB win "Message MGMT"
    def open_message_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if file_path:
            self.df = pd.read_csv(file_path, sep=';')
            self.display_dataframe()                

        
            

if __name__ == '__main__':
    logging.info(f'Application start now: {datetime.now()}')
    print(f'Application start now: {datetime.now()}')
    
    app = CanMatrixApp()
    app.mainloop()


    """
    SNIP
        #from DF to string
        for idx, row in self.DATAFRAMEMSGdata.iloc[:, :3].iterrows():
            s = " | ".join(map(str, row.values))  # customize separator if needed

        DBC ECU param
        #print(f"ecu.attributes {ecu.attributes}")
        #print(f"ecu.attributes.get(NmStationAddress) {ecu.attributes.get("NmStationAddress")}")
        #print(f"comment  {ecu.comment}") 

        GET FRAME 
        self.dbnew.frames[msg_name]
            Found returns a Frame.
            Not found raises KeyError.
        self.dbnew.frame_by_name(msg_name)
            Found  returns a Frame.
            Not found returns None (no exception).

        FRAME attribute data type
            target_frame.name              # str: Frame/message name (e.g., "EngineStatus")
            target_frame.arbitration_id    # canmatrix.ArbitrationId: holds the CAN ID and flags
                target_frame.arbitration_id.id        # int: numeric CAN ID (e.g., 0x123)
                target_frame.arbitration_id.extended  # bool: True for 29-bit (extended), False for 11-bit (standard)
            target_frame.size              # int: DLC (data length) in bytes (0..8 for classic CAN, up to 64 for CAN FD)
            target_frame.signals           # list[canmatrix.Signal]: signals contained in the frame
            target_frame.comment           # Optional[str]: free-text comment/description
            target_frame.cycle_time        # Optional[int]: transmit period in ms (if used in your flow)
            target_frame.receivers         # list[str]: (some toolflows store at signal-level; frame may have this list)
            target_frame.transmitters      # list[str]: ECUs that transmit the frame
            target_frame.is_fd             # Optional[bool]: True if CAN FD frame (depending on version)

        #frame attribute distionary
        for k, v in MSGframe2update.attributes.items():
            print(f" FRAMESSSSSSS da copiareEEEEEE-{k}: -{v}-")
        
        for attr_name, attr_value in target_frame_test.attributes.items():
            print(f"value {attr_name} = {attr_value}")
            print(f"type {type(attr_name)} = {type(attr_value)}")

        #dbc paraemter 
        read
        print(f"Netwprk1: {self.dbnew.attributes.get("ProtocolType") }")
        write
        self.dbnew.add_attribute("ProtocolType", "J1939")

        #MSGframe2updatearbextended=bool(MSGframe2update.arbitration_id.extended)
        
            
        #delete message
            #self.dbnew.frames.remove(MSGframe2update)
            #self.get_or_create_frame(MSGframe2updatename)
        
    """