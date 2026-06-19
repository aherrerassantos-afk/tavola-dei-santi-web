tell application "Mail"
    set theMessage to make new outgoing message with properties {subject:"Foto Campagna - Tavola dei Santi", content:"Ciao,\n\nIn allegato trovi il PDF con tutte le foto generate per la campagna branding (Toscano IGP nei campi, a tavola, in cucina e per la colazione).\n\nSaluti,\nTavola dei Santi AI\n", visible:true}
    tell theMessage
        make new to recipient at end of to recipients with properties {address:"tavoladeisanti@gmail.com"}
        make new attachment with properties {file name:(POSIX file "/Users/andresjulianherrerasantos/Desktop/tavola dei santi/Campagna_Tavola_Dei_Santi.pdf")} at after the last paragraph
    end tell
    activate
end tell
