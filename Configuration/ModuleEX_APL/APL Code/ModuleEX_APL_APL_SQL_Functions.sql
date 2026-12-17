{
  "Key": "DR1759198981846",
  "Name": "APL_SQL_Functions",
  "Type": "APL Code",
  "Version": 5,
  "Folder": "ModuleEX_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "Definition": "
//외상수출채권매입의뢰서 송신  EXIF002

final string SQL_EXIF002_INS =
\"INSERT INTO OANEGO_IF\" +
\"       ( SN, COMPID, SENDCODE, SENDSUBCODE, RCVCODE, RCVSUBCODE, RCVNAME, DOCNM, DOCCD, DOCIDT, DOCFNCTCD, DOCRESPTYCD,\" +
\"         TRANSACTIONTYPECODE, TRANSACTIONCLASSCODE, TRANSACTIONCLASSTEXT, IMPORTERTYPECODE, BANKCODE, BANKNAME,\" +
\"         BANKBRANCHNAME, BANKCOUNTRYCODE, APPLICATIONDATE, PLANNEDSETTLEMENTDATE, VALUEDATE, EXPIREDATE, CONTRACTDATE,\" +
\"         SHIPPINGDATE, CONTRACTNUMBER, PAYMENTTERMSCODE, PAYMENTTERMSTEXT, APPLICANTIDENTIFIER, APPLICANTORGNAME1,\" +
\"         APPLICANTORGNAME2, APPLICANTORGNAME3, APPLICANTADDRESSTEXT1, APPLICANTADDRESSTEXT2, APPLICANTADDRESSTEXT3,\" +
\"         SIGNATUREORGNAME, SIGNATURENAME, SIGNATUREVALUETEXT, IMPORTERORGNAME1, IMPORTERORGNAME2, IMPORTERORGNAME3,\" +
\"         IMPORTERADDRESSTEXT1, IMPORTERADDRESSTEXT2, IMPORTERADDRESSTEXT3, IMPORTERCOUNTRYCODE, FORWARDERORGNAME1,\" +
\"         FORWARDERORGNAME2, FORWARDERORGNAME3, INSURANCEORGNAME1, INSURANCEORGNAME2, INSURANCEORGNAME3, CONTRACTAMOUNT,\" +
\"         CONTRACTAMOUNTCURRENCY, NEGOTOTALAMOUNT, NEGOTOTALAMOUNTCURRENCY, FOBTOTALAMOUNT, FOBTOTALAMOUNTCURRENCY,\" +
\"         BANKTRANSACTIONDESCRIPTION1, BANKTRANSACTIONDESCRIPTION2, BANKTRANSACTIONDESCRIPTION3,\" +
\"         BANKTRANSACTIONDESCRIPTION4, BANKTRANSACTIONDESCRIPTION5, INCOTERMSCODE, INCOTERMSDESCRIPTIONTEXT,\" +
\"         LOADINGCOUNTRYCODE, LOADINGLOCATIONCODE, LOADINGLOCATIONDESCRIPTION, DESTINATIONCOUNTRYCODE,\" +
\"         DESTINATIONLOCATIONCODE, DESTINATIONLOCATIONDESCRIPTION, RESHIPMENTCOUNTRYCODE, RESHIPMENTLOCATIONCODE,\" +
\"         RESHIPMENTLOCATIONDESCRIPTION, DELIVERYCOUNTRYCODE, DELIVERYLOCATIONDESCRIPTION, CARRIERVEHICLEIDENTIFIER1,\" +
\"         CARRIERVEHICLEIDENTIFIER2, CARRIERVEHICLETYPECODE1, CARRIERVEHICLETYPECODE2, CARRIERMRNIDENTIFIER1,\" +
\"         CARRIERMRNIDENTIFIER2, CARRIERVEHICLENAME1, CARRIERVEHICLENAME2, TOTALDOCQUANTITY, CONTRACTDOCQUANTITY,\" +
\"         EXPORTDECLARATIONDOCQUANTITY, COMMERCIALINVOICEDOCQUANTITY, PACKINGLISTDOCUMENTQUANTITY, BLDOCUMENTQUANTITY,\" +
\"         AWBDOCUMENTQUANTITY, ADDITIONALDOCUMENT1, ADDITIONALDOCUMENT2, ADDITIONALDOCUMENT3, ADDITIONALDOCUMENT4,\" +
\"         ADDITIONALDOCUMENT5, IF_SEQ, IF_FLAG, ERP_STATUS, INSERT_DATE,BPID )\" +
\"VALUES ( :1,  :2,  :3,  :4,  :5,  :6,  :7,  :8,  :9,  :10, :11, :12, :13, :14, :15, :16, :17, :18, :19, :20,\" +
\"         :21, :22, :23, :24, :25, :26, :27, :28, :29, :30, :31, :32, :33, :34, :35, :36, :37, :38, :39, :40,\" +
\"         :41, :42, :43, :44, :45, :46, :47, :48, :49, :50, :51, :52, :53, :54, :55, :56, :57, :58, :59, :60,\" +
\"         :61, :62, :63, :64, :65, :66, :67, :68, :69, :70, :71, :72, :73, :74, :75, :76, :77, :78, :79, :80,\" +
\"         :81, :82, :83, :84, :85, :86, :87, :88, :89, :90, :91, :92, :93, :94, :95, :96, :97, :98, :99, :100,\" + 
\"         :101)\";

final string SQL_EXIF002_IDOC_INS =
\"INSERT INTO OANEGO_DOC_IF\" +
\"       ( SN, DOCSN, IF_SEQ, EXPORTDECLARATIONIDENTIFIER, COMMERCIALINVOICEIDENTIFIER, EXPORTDECLARATIONPRESENTDATE,\" +
\"         COMMERCIALINVOICEDATE, TOTALAMOUNT, TOTALAMOUNTCURRENCY, NEGOAMOUNT, NEGOAMOUNTCURRENCY, FOBAMOUNT,\" +
\"         FOBAMOUNTCURRENCY, HSCODE, ITEMNAME, ITEMWEIGHT, ITEMWEIGHTUNIT, ITEMQUANTITY, ITEMQUANTITYUNIT )\" +
\"VALUES ( :1,  :2,  :3,  :4,  :5,  :6,  :7,  :8,  :9,  :10, :11, :12, :13, :14, :15, :16, :17, :18, :19 )\" ;

final string SQL_EXIF002_ITEM_INS =
\"INSERT INTO OANEGO_ITEM_IF\" +
\"       ( SN, DOCSN, ITEMSN, IF_SEQ, DESCRIPTIONTEXT1, DESCRIPTIONTEXT2, DESCRIPTIONTEXT3, DESCRIPTIONTEXTCURR,\" +
\"         DESCRIPTIONTEXT4, DESCRIPTIONTEXTUNIT, DESCRIPTIONTEXT5 )\" +
\"VALUES ( :1,  :2,  :3,  :4,  :5,  :6,  :7,  :8,  :9,  :10, :11 )\";

final string SQL_EXIF002_BLINFO_INS =
\"INSERT INTO OANEGO_BLINFO_IF\" +
\"       ( SN, DOCSN, BLINFOSN, IF_SEQ, BLIDENTIFIER, AWBIDENTIFIER, SHIPPINGDATE )\" +
\"VALUES ( :1,  :2,  :3,  :4,  :5,  :6,  :7 )\";


//SAP 수출입(EX) EXIF004
final string SQL_EXIF004_SEL =
\t\"SELECT \" +
    \"    TO_CHAR(SN) AS SN, \" +
    \"    TO_CHAR(IF_SEQ) AS IF_SEQ, \" +
    \"    'OANEGO_IF' AS TABLE_NAME, \" +
\t\"    BPID, \" +
    \"    IF_FLAG, \" +
    \"    EDI_STATUS, \" +
    \"    EDI_DATE, \" +
    \"    EAI_STATUS \" +
    \"FROM OANEGO_IF \" +
    \"WHERE EAI_STATUS = ? \" +
\t\"      AND (BPID = 'HQ' or BPID ='VJ') \";
    
final string SQL_EXIF004_OANEGO_UP = 
    \"UPDATE OANEGO_IF \" +
    \"   SET EAI_STATUS = ?, \" +
    \"       EAI_DATE = TO_CHAR(SYSDATE, 'YYYYMMDDHH24MISS') \" +
    \" WHERE SN = ? \" +
    \"   AND IF_SEQ = ?\" +
\t\"   AND BPID = ?\" ;

final string SQL_EXIF004_APPCOP_UP = 
    \"UPDATE APPCOP_IF \" +
    \"   SET EAI_STATUS = ?, \" +
    \"       EAI_DATE = TO_CHAR(SYSDATE, 'YYYYMMDDHH24MISS') \" +
    \" WHERE SN = ? \" +
    \"   AND IF_SEQ = ?\";

final string SQL_EXIF004_PAYORD_UP = 
    \"UPDATE PAYORD_IF \" +
    \"   SET EAI_STATUS = ?, \" +
    \"       EAI_DATE = TO_CHAR(SYSDATE, 'YYYYMMDDHH24MISS') \" +
    \" WHERE SN = ? \" +
    \"   AND IF_SEQ = ?\";
    
           
           
                    
    
// 입금통지서 수신 IMIF003SELECT  amd 필드 10.4 쿼리변경
final string SQL_CREADV_EXIF003= \"SELECT \" +
        \"Sn, Compid, Rcvcode, Rcvsubcode, Sendcode, Sendname, Sendsubcode, Docnm, Doccd, Docidt, \" +
        \"Docfnctcd, Docresptycd, Credadvnotidt, Rmitdt, Postdt, Execdt, Addrefidt, Paydtaildesctxt1, \" +
        \"Paydtaildesctxt2, Paydtaildesctxt3, Paydtaildesctxt4, Paydtaildesctxt5, NVL(TO_CHAR(Rcvamtamtbasamt,'FM9999999990.0000'),'') AS Rcvamtamtbasamt, \" +
        \"Rcvamtamtbasamtcurr, NVL(TO_CHAR(Postamtamtbasamt,'FM9999999990.0000'),'') AS Postamtamtbasamt, Postamtamtbasamtcurr, NVL(TO_CHAR(Cvrtamtamtbasamt,'FM9999999990.0000'),'') AS Cvrtamtamtbasamt, \" +
        \"Cvrtamtamtbasamtcurr, NVL(TO_CHAR(Cvrtamtamtcvrtamt,'FM9999999990.0000'),'') AS Cvrtamtamtcvrtamt, Cvrtamtamtcvrtamtcurr, Cvrtamtexchrtexchrtsrccurr, \" +
        \"Cvrtamtexchrtexchrttgtcurr, Cvrtamtexchrtexchrtcalcrtnum, Cvrtamtexchrtexchrtissdt, \" +
        \"Benebkaccnidt, Benebkaccnhldnm1, Benebkaccnhldnm2, Benebkaccncurr, Benebkorgidt, \" +
        \"Benebkorgrespagncd, Benebkorgnm, Benebkbrannm, Ordbkaccnidt, Ordbkaccnhldnm1, \" +
        \"Ordbkaccnhldnm2, Ordbkaccncurr, Ordbkorgidt, Ordbkorgrespagncd, Ordbkorgnm, Ordbkbrannm, \" +
        \"Beneorgorgnm, Beneptorgorgceonm, Beneptaddraddrln1txt, Beneptaddraddrln2txt, \" +
        \"Beneptaddraddrln3txt, Applptorgorgnm, Applptorgorgceonm, Applptaddraddrln1txt, \" +
        \"Applptaddraddrln2txt, Applptaddraddrln3txt, Bksignptorgorgnm, Bksignptorgorgceonm, \" +
        \"Bksignptptsignvaltxt, Ptinstptinstinstptcd1, Ptinstptinstinstptcd2, Ptinstptinstinstdptcd1, \" +
        \"Ptinstptinstinstdptcd2, Ptinstptinstothinfdesctxt11, Ptinstptinstothinfdesctxt21, \" +
        \"Ptinstptinstothinfdesctxt31, Ptinstptinstothinfdesctxt41, Ptinstptinstothinfdesctxt51, \" +
        \"Ptinstptinstothinfdesctxt12, Ptinstptinstothinfdesctxt22, Ptinstptinstothinfdesctxt32, \" +
        \"Ptinstptinstothinfdesctxt42, Ptinstptinstothinfdesctxt52, Addchrgaddchrgsetlcd1, \" +
        \"Addchrgaddchrgsetlcd2, Addchrgaddchrgsetlcd3, Addchrgaddchrgsetlcd4, Addchrgaddchrgsetlcd5, \" +
        \"Addchrgaddchrgtotamtcurr1, Addchrgaddchrgtotamtcurr2, Addchrgaddchrgtotamtcurr3, \" +
        \"Addchrgaddchrgtotamtcurr4, Addchrgaddchrgtotamtcurr5, NVL(TO_CHAR(Addchrgaddchrgtotamt1,'FM9999999990.0000'),'') AS Addchrgaddchrgtotamt1, \" +
        \"NVL(TO_CHAR(Addchrgaddchrgtotamt2,'FM9999999990.0000'),'') AS Addchrgaddchrgtotamt2, NVL(TO_CHAR(Addchrgaddchrgtotamt3,'FM9999999990.0000'),'') AS Addchrgaddchrgtotamt3, \"+
\t\t\"NVL(TO_CHAR(Addchrgaddchrgtotamt4,'FM9999999990.0000'),'') AS Addchrgaddchrgtotamt4, NVL(TO_CHAR(Addchrgaddchrgtotamt5,'FM9999999990.0000'),'') AS Addchrgaddchrgtotamt5, \" +
        \"Requdocurequdocucd1, Requdocurequdocucd2, Requdocurequdocucd3, Requdocurequdocucd4, \" +
        \"Requdocurequdocucd5, Requdocurequdocucd6, Requdocurequdocucd7, Requdocurequdocucd8, \" +
        \"Requdocurequdocucd9, Requdocurequdocucd10, Requdocurequdocurefidt1, Requdocurequdocurefidt2, \" +
        \"Requdocurequdocurefidt3, Requdocurequdocurefidt4, Requdocurequdocurefidt5, \" +
        \"Requdocurequdocurefidt6, Requdocurequdocurefidt7, Requdocurequdocurefidt8, \" +
        \"Requdocurequdocurefidt9, Requdocurequdocurefidt10, Requdocurequdocuaddrefidt1, \" +
        \"Requdocurequdocuaddrefidt2, Requdocurequdocuaddrefidt3, Requdocurequdocuaddrefidt4, \" +
        \"Requdocurequdocuaddrefidt5, Requdocurequdocuaddrefidt6, Requdocurequdocuaddrefidt7, \" +
        \"Requdocurequdocuaddrefidt8, Requdocurequdocuaddrefidt9, Requdocurequdocuaddrefidt10, \" +
        \"Requdocurequdocuissdt1, Requdocurequdocuissdt2, Requdocurequdocuissdt3, Requdocurequdocuissdt4, \" +
        \"Requdocurequdocuissdt5, Requdocurequdocuissdt6, Requdocurequdocuissdt7, Requdocurequdocuissdt8, \" +
        \"Requdocurequdocuissdt9, Requdocurequdocuissdt10 \" +
        \"FROM CREADV WHERE PISTAT = ? \";
\t\t
\t\t
final string SQL_CREADVSUB_EXIF003= \"SELECT \" +
        \"s.Sn, Subsn, Varientid, Addchrgchrgchrgtycd, Addchrgchrgchrgbasamt, \" +
        \"Addchrgchrgchrgbasamtcurr, Addchrgchrgchrgamt, Addchrgchrgchrgamtcurr, \" +
        \"Addchrgchrgexchrtsrccurr, Addchrgchrgexchrttgtcurr, Addchrgchrgexchrtcalcrtnum, \" +
        \"Addchrgchrgexchrtissdt \" +
        \"FROM CREADVSUB s, CREADV m \" +
        \"WHERE s.Sn = m.Sn \" +
        \"AND m.pistat = ? \";\t
        
final string SQL_CREADV_EXIF003_RESULT= 
        \"UPDATE CREADV \" +
        \"   SET PICODE = ?, \" +
        \"       PISTAT = ?, \" +
        \"       PIDATE = ?, \" +
        \"       PITIME = ? \" +
        \" WHERE SN = ?\";                 

final string SQL_FINBIL_EXIF005= 
    \"SELECT \" +
    \"Sn, Compid, Rcvcode, Rcvsubcode, Sendcode, Sendsubcode, Sendname, Docnm, Doccd, Docidt, \" +
    \"Docfnctcd, Docresptycd, Docusgcd, Docusgdesctxt, Lettofcredrefcd, Lettofcredrefidt, Appidt, Bkrefidt, Addrefidt, Tracdt, \" +
    \"Notifdt, Paytrmtycd, Paytrm, Negodfccd, Renegocd, Addinfotxt1, Addinfotxt2, Addinfotxt3, Addinfotxt4, Addinfotxt5, \" +
    \"Negobkorgidt, Negobkorgnm, Negobkbranorgnm, Custrptorgnm, Custrptorgceonm, Custrptaddrln1txt, Custrptaddrln2txt, Custrptaddrln3txt, \" +
    \"Bksignptorgnm, Bksignptorgceonm, Bksignptsignvaltxt, \" +
    \"Bilamttycd11, Bilamtfobrtnume11, Bilamtgurrtnume11, Bilamtbasamt11, Bilamtbasamtcurr11, Bilamtcnvamt11, Bilamtcnvamtcurr11, Exchrtcalrtnume11, \" +
    \"Bilamttycd12, Bilamtfobrtnume12, Bilamtgurrtnume12, Bilamtbasamt12, Bilamtbasamtcurr12, Bilamtcnvamt12, Bilamtcnvamtcurr12, Exchrtcalrtnume12, \" +
    \"Bilamttycd13, Bilamtfobrtnume13, Bilamtgurrtnume13, Bilamtbasamt13, Bilamtbasamtcurr13, Bilamtcnvamt13, Bilamtcnvamtcurr13, Exchrtcalrtnume13, \" +
    \"Bilamttycd14, Bilamtfobrtnume14, Bilamtgurrtnume14, Bilamtbasamt14, Bilamtbasamtcurr14, Bilamtcnvamt14, Bilamtcnvamtcurr14, Exchrtcalrtnume14, \" +
    \"Bilamttycd15, Bilamtfobrtnume15, Bilamtgurrtnume15, Bilamtbasamt15, Bilamtbasamtcurr15, Bilamtcnvamt15, Bilamtcnvamtcurr15, Exchrtcalrtnume15, \" +
    \"Addcharsettcd1, Addcharfinamt1, Addcharfinamtcurr1, Addchartotamt1, Addchartotamtcurr1, \" +
    \"Addcharsettcd2, Addcharfinamt2, Addcharfinamtcurr2, Addchartotamt2, Addchartotamtcurr2, \" +
    \"Addcharsettcd3, Addcharfinamt3, Addcharfinamtcurr3, Addchartotamt3, Addchartotamtcurr3, \" +
    \"Addcharsettcd4, Addcharfinamt4, Addcharfinamtcurr4, Addchartotamt4, Addchartotamtcurr4 \" +
    \"FROM Finbil \" +
    \"WHERE Pistat = ?\";       
    
final string SQL_FINBILSUB_EXIF005= \"SELECT \" +
        \"s.SN, \" +
        \"s.SUBSN, \" +
        \"s.VARIENTCODE, \" +
        \"s.VARIENTID, \" +
        \"s.ADDCHARIDT, \" +
        \"s.ADDCHARTYCD, \" +
        \"s.ADDCHARRTNUME, \" +
        \"s.ADDCHARBASAMT, \" +
        \"s.ADDCHARBASAMTCURR, \" +
        \"s.ADDCHARAMT, \" +
        \"s.ADDCHARAMTCURR, \" +
        \"s.ADDCHARAPLDDAYSNUME, \" +
        \"s.ADDCHARAPLDPERIDTCD, \" +
        \"s.ADDCHAREXCHRTCALRTNUME \" +
        \"FROM FINBILSUB s, Finbil m \" +
        \"WHERE s.Sn = m.Sn \" +        
        \"AND m.pistat = ? \";   
        
final string SQL_FINBILEXIF005_RESULT = 
        \"UPDATE Finbil \" +
        \"   SET PICODE = ?, \" +
        \"       PISTAT = ?, \" +
        \"       PIDATE = ?, \" +
        \"       PITIME = ? \" +
        \" WHERE SN = ?\";            
        
final string SQL_GENRES_EXIF001 = 
    \"SELECT \" +
    \"    Sn, Compid, Sendcode, Sendsubcode, Sendname, \" +
    \"    Rcvcode, Rcvsubcode, Rcvname, \" +
    \"    Docnm, Doccd, Docidt, Docfnctcd, Docresptycd, Docsnddt, \" +
    \"    Rcptorgnm1, Rcptorgnm2, Rcptorgnm3, \" +
    \"    Sndptorgnm1, Sndptorgnm2, Sndptorgnm3, \" +
    \"    Docrcidt, Docsndidt, Othrefidt, \" +
    \"    Refdocnm1, Refdocnm2, Refdocnm3, Refdocnm4, Refdocnm5 \" +
    \"FROM GENRES \" +
    \"WHERE Pistat = ?\";
    
 final string SQL_GENRESSUB_EXIF001 =  
      \"SELECT\" +
      \"  s.Sn, s.Ftxsn, s.Varientcode, s.Varientid, s.Fdesc, s.Desclen \" +
      \"FROM GENRESFTX s, GENRES m \" +
        \"WHERE s.Sn = m.Sn \" +        
        \"AND m.pistat = ? \";       
        
final string SQL_GENRESEXIF001_RESULT = 
        \"UPDATE GENRES \" +
        \"   SET PICODE = ?, \" +
        \"       PISTAT = ?, \" +
        \"       PIDATE = ?, \" +
        \"       PITIME = ? \" +
        \" WHERE SN = ?\";          
        
// ==================== TradeAppPcr (EX-IF006) INSERT SQL ====================

// APPPCR_MASTER INSERT
final string SQL_IF006_APPPCR_MASTER =
\"INSERT INTO APPPCR_IF \" +
\"(IF_SEQ, SN, COMPID, SENDCODE, SENDSUBCODE, RCVCODE, RCVSUBCODE, RCVNAME, \" +
\" DOCNM, DOCCD, BFOMODIFYPURORDIDT, DOCIDT, DOCFNCTCD, DOCRESPTYCD, REFDOCTYCD, REFDOCIDT, \" +
\" ISSCD, APPLPTORGNM, APPLPTORGCEONM, APPLPTORGIDT, APPLPTADDRLN1TXT, APPLPTADDRLN2TXT, APPLPTADDRLN3TXT, \" +
\" SPLRPTORGCD, SPLRPTORGNM, SPLRPTORGCEONM, SPLRPTORGIDT, SPLRPTADDRLN1TXT, SPLRPTADDRLN2TXT, SPLRPTADDRLN3TXT, \" +
\" MATDOMORFONTYPECD, MATDOMORFONDSC, SMYTOTQTY, SMYTOTQTYUNIT, SMYTOTAMT, SMYTOTAMTCURR, \" +
\" SMYTOTFONAMT, SMYTOTFONAMTCURR, SMYALLOWCHARIND, SMYALLOWCHARAMT1, SMYALLOWCHARAMTCURR1, \" +
\" SMYALLOWCHARAMT2, SMYALLOWCHARAMTCURR2, SMYSIGNPTORGNM, SMYSIGNPTORGCEONM, SMYSIGNPTVALTXT, \" +
\" SMYCONFBKORGCOMPID, SMYCONFBKORGIDT, SMYCONFBKORGNM, SMYCONFBKBRANORGNM, \" +
\" SMYISSBKORGCOMPID, SMYISSBKORGIDT, SMYISSBKORGNM, SMYISSBKBRANORGNM, \" +
\" ITMPURCDT, IMEXCD, PCRLICSN, STATUS, USEYN, INSDT, INSID, UPTDT, UPTID, \" +
\" SPLRPTMAILIDT, SPLRPTMAILDMN, IF_FLAG, ERP_STATUS, INSERT_DATE, EDI_STATUS, EDI_DATE, EAI_STATUS, EAI_DATE) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13, :14, :15, :16, :17, :18, :19, :20, \" +
\"        :21, :22, :23, :24, :25, :26, :27, :28, :29, :30, :31, :32, :33, :34, :35, :36, :37, :38, :39, :40, \" +
\"        :41, :42, :43, :44, :45, :46, :47, :48, :49, :50, :51, :52, :53, :54, :55, :56, :57, :58, :59, :60, \" +
\"        :61, :62, :63, :64, :65, :66, :67, :68, :69, :70, :71, :72)\";

// APPPCRLITEM_DETAIL INSERT
final string SQL_IF006_APPPCRLITEM_DETAIL =
\"INSERT INTO APPPCRLITEM_IF \" +
\"(IF_SEQ, SN, ITMSN, ITMCD, HSCD, ITMNM1, ITMNM2, ITMNM3, ITMNM4, ITMNM5, \" +
\" ITMFTX1, ITMFTX2, ITMFTX3, ITMFTX4, ITMFTX5, \" +
\" LNITMNTDESCTXT1, LNITMNTDESCTXT2, LNITMNTDESCTXT3, LNITMNTDESCTXT4, LNITMNTDESCTXT5, \" +
\" UNTPRCAMT, LNITMBSPRCBSQTY, LNITMBSPRCBSQTYUNIT, QTY, QTYUNIT, AMT, AMTCURR, ITMPURCDT, \" +
\" LNITMFRGAMTCURR, LNITMFRGAMT, LNITMFRGBSAMTCURR, LNITMFRGBSAMT, \" +
\" LNITMALLCHARINDI, LNITMALLCHARAMTCURR, LNITMALLCHARAMT, \" +
\" LNITMALLCHARUSDAMTCURR, LNITMALLCHARUSDAMT, \" +  // ← 추가!
\" PKGQTY, PKGQTYUNIT, NETWGT, NETWGTUNIT, TOTWG, TOTWGUNIT, MESMT, MESMTUNIT) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13, :14, :15, :16, :17, :18, :19, :20, \" +
\"        :21, :22, :23, :24, :25, :26, :27, :28, :29, :30, :31, :32, :33, :34, :35, \" +
\"        :36, :37, :38, :39, :40, :41, :42, :43, :44, :45)\";

// APPPCRLITEM_FTX_DETAIL INSERT
final string SQL_IF006_APPPCRLITEM_FTX_DETAIL =
\"INSERT INTO APPPCRLITEMFTX_IF \" +
\"(IF_SEQ, SN, ITMSN, FTXSN, VARIENTCODE, VARIENTID, FDESC, DESCLEN) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8)\";

// APPPCRBASDOC_DETAIL INSERT
final string SQL_IF006_APPPCRBASDOC_DETAIL =
\"INSERT INTO APPPCRBASDOC_IF \" +
\"(IF_SEQ, SN, BASDOCSN, SMYREFINFODOCCD, SMYREFINFODOCIDT, SMYREFINFOCLASIDHSIDT, ITMCD, \" +
\" SMYREFINFOITMNM1, SMYREFINFOITMNM2, SMYREFINFOITMNM3, SMYREFINFOITMNM4, SMYREFINFOITMNM5, \" +
\" SMYREFINFOLETTOFCREDAMTCURR, SMYREFINFOLETTOFCREDAMT, SMYREFINFOLETTOFCREDEFFDT, SMYREFINFOSHPMSHIPDT, \" +
\" NEWMODYN, ISUENUM, BASDOCREMAMTCURR, BASDOCREMAMT, BASDOCUSEAMTCURR, BASDOCUSEAMT, \" +
\" CONFBKIDT, CONFBKNM, CONFBKBRANNM, APPRDOSN, NTNCD, TAXQTY) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11, :12, :13, :14, :15, :16, :17, :18, :19, :20, \" +
\"        :21, :22, :23, :24, :25, :26, :27, :28)\";

// APPPCRBASDOC_FTX_DETAIL INSERT
final string SQL_IF006_APPPCRBASDOC_FTX_DETAIL =
\"INSERT INTO APPPCRBASDOCFTX_IF \" +
\"(IF_SEQ, SN, BASDOCSN, FTXSN, VARIENTCODE, VARIENTID, FDESC, DESCLEN) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8)\";

// ==================== TradeOanego (EX-IF007) INSERT SQL ====================

// OANEGO INSERT (104개 컬럼)
final string SQL_IF007_OANEGO =
\"INSERT INTO OANEGO_IF \" +
\"(SN, COMPID, SENDCODE, SENDSUBCODE, RCVCODE, RCVSUBCODE, RCVNAME, DOCNM, DOCCD, DOCIDT, \" +
\" DOCFNCTCD, DOCRESPTYCD, TRANSACTIONTYPECODE, TRANSACTIONCLASSCODE, TRANSACTIONCLASSTEXT, \" +
\" IMPORTERTYPECODE, BANKCODE, BANKNAME, BANKBRANCHNAME, BANKCOUNTRYCODE, \" +
\" APPLICATIONDATE, PLANNEDSETTLEMENTDATE, VALUEDATE, EXPIREDATE, CONTRACTDATE, \" +
\" SHIPPINGDATE, CONTRACTNUMBER, PAYMENTTERMSCODE, PAYMENTTERMSTEXT, APPLICANTIDENTIFIER, \" +
\" APPLICANTORGNAME1, APPLICANTORGNAME2, APPLICANTORGNAME3, APPLICANTADDRESSTEXT1, \" +
\" APPLICANTADDRESSTEXT2, APPLICANTADDRESSTEXT3, SIGNATUREORGNAME, SIGNATURENAME, \" +
\" SIGNATUREVALUETEXT, IMPORTERORGNAME1, IMPORTERORGNAME2, IMPORTERORGNAME3, \" +
\" IMPORTERADDRESSTEXT1, IMPORTERADDRESSTEXT2, IMPORTERADDRESSTEXT3, IMPORTERCOUNTRYCODE, \" +
\" FORWARDERORGNAME1, FORWARDERORGNAME2, FORWARDERORGNAME3, INSURANCEORGNAME1, \" +
\" INSURANCEORGNAME2, INSURANCEORGNAME3, CONTRACTAMOUNT, CONTRACTAMOUNTCURRENCY, \" +
\" NEGOTOTALAMOUNT, NEGOTOTALAMOUNTCURRENCY, FOBTOTALAMOUNT, FOBTOTALAMOUNTCURRENCY, \" +
\" BANKTRANSACTIONDESCRIPTION1, BANKTRANSACTIONDESCRIPTION2, BANKTRANSACTIONDESCRIPTION3, \" +
\" BANKTRANSACTIONDESCRIPTION4, BANKTRANSACTIONDESCRIPTION5, INCOTERMSCODE, \" +
\" INCOTERMSDESCRIPTIONTEXT, LOADINGCOUNTRYCODE, LOADINGLOCATIONCODE, LOADINGLOCATIONDESCRIPTION, \" +
\" DESTINATIONCOUNTRYCODE, DESTINATIONLOCATIONCODE, DESTINATIONLOCATIONDESCRIPTION, \" +
\" RESHIPMENTCOUNTRYCODE, RESHIPMENTLOCATIONCODE, RESHIPMENTLOCATIONDESCRIPTION, \" +
\" DELIVERYCOUNTRYCODE, DELIVERYLOCATIONDESCRIPTION, CARRIERVEHICLEIDENTIFIER1, \" +
\" CARRIERVEHICLEIDENTIFIER2, CARRIERVEHICLETYPECODE1, CARRIERVEHICLETYPECODE2, \" +
\" CARRIERMRNIDENTIFIER1, CARRIERMRNIDENTIFIER2, CARRIERVEHICLENAME1, CARRIERVEHICLENAME2, \" +
\" TOTALDOCQUANTITY, CONTRACTDOCQUANTITY, EXPORTDECLARATIONDOCQUANTITY, \" +
\" COMMERCIALINVOICEDOCQUANTITY, PACKINGLISTDOCUMENTQUANTITY, BLDOCUMENTQUANTITY, \" +
\" AWBDOCUMENTQUANTITY, ADDITIONALDOCUMENT1, ADDITIONALDOCUMENT2, ADDITIONALDOCUMENT3, \" +
\" ADDITIONALDOCUMENT4, ADDITIONALDOCUMENT5, IF_SEQ, IF_FLAG, ERP_STATUS, INSERT_DATE, \" +
\" EDI_STATUS, EDI_DATE, EAI_STATUS, EAI_DATE) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, \" +
\"        :11, :12, :13, :14, :15, :16, :17, :18, :19, :20, \" +
\"        :21, :22, :23, :24, :25, :26, :27, :28, :29, :30, \" +
\"        :31, :32, :33, :34, :35, :36, :37, :38, :39, :40, \" +
\"        :41, :42, :43, :44, :45, :46, :47, :48, :49, :50, \" +
\"        :51, :52, :53, :54, :55, :56, :57, :58, :59, :60, \" +
\"        :61, :62, :63, :64, :65, :66, :67, :68, :69, :70, \" +
\"        :71, :72, :73, :74, :75, :76, :77, :78, :79, :80, \" +
\"        :81, :82, :83, :84, :85, :86, :87, :88, :89, :90, \" +
\"        :91, :92, :93, :94, :95, :96, :97, :98, :99, :100, \" +
\"        :101, :102, :103, :104)\";

// OANEGO_DOC INSERT (19개 컬럼)
final string SQL_IF007_OANEGO_DOC =
\"INSERT INTO OANEGO_DOC_IF \" +
\"(SN, DOCSN, IF_SEQ, EXPORTDECLARATIONIDENTIFIER, COMMERCIALINVOICEIDENTIFIER, \" +
\" EXPORTDECLARATIONPRESENTDATE, COMMERCIALINVOICEDATE, TOTALAMOUNT, TOTALAMOUNTCURRENCY, \" +
\" NEGOAMOUNT, NEGOAMOUNTCURRENCY, FOBAMOUNT, FOBAMOUNTCURRENCY, HSCODE, ITEMNAME, \" +
\" ITEMWEIGHT, ITEMWEIGHTUNIT, ITEMQUANTITY, ITEMQUANTITYUNIT) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, \" +
\"        :11, :12, :13, :14, :15, :16, :17, :18, :19)\";

// OANEGO_ITEM INSERT (11개 컬럼)
final string SQL_IF007_OANEGO_ITEM =
\"INSERT INTO OANEGO_ITEM_IF \" +
\"(SN, DOCSN, ITEMSN, IF_SEQ, DESCRIPTIONTEXT1, DESCRIPTIONTEXT2, DESCRIPTIONTEXT3, \" +
\" DESCRIPTIONTEXTCURR, DESCRIPTIONTEXT4, DESCRIPTIONTEXTUNIT, DESCRIPTIONTEXT5) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11)\";

// OANEGO_BLINFO INSERT (7개 컬럼)
final string SQL_IF007_OANEGO_BLINFO =
\"INSERT INTO OANEGO_BLINFO_IF \" +
\"(SN, DOCSN, BLINFOSN, IF_SEQ, BLIDENTIFIER, AWBIDENTIFIER, SHIPPINGDATE) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7)\";

// ==================== JaepumMaster (IM-IF001) INSERT SQL ====================

// JAEPUM_M INSERT (11개 컬럼)
final string SQL_EXIM001_JAEPUM_M =
\"INSERT INTO JAEPUM_M \" +
\"(JAE_CODE, JAE_JUKDAY1, JAE_JUKDAY2, JAE_HSCODE, JAE_GUKUK1, JAE_GUKUK2, \" +
\" JAE_GUKUK3, JAE_GUKUK4, JAE_GUKUK5, JAE_GUKUK6, JAE_DAN) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, :11)\";

// ZJAEPUM_S INSERT (27개 컬럼)
final string SQL_EXIM001_ZJAEPUM_S =
\"INSERT INTO JAEPUM_S \" +
\"(JAE_CODE, JAE_JUKDAY1, JAE_JUKDAY2, JAE_J_CODE, JAE_JS_CODE, JAE_HSCODE, \" +
\" JAE_GUKUK1, JAE_GUKUK2, JAE_GUKUK3, JAE_GUKUK4, JAE_GUKUK5, JAE_GUKUK6, \" +
\" JAE_DAN, JAE_BLOCK, JAE_MUL_GU, JAE_BI_GU, JAE_BU_BI, JAE_JJ_BI, \" +
\" JAE_DAE_GU, JAE_DJ_CODE1, JAE_DJS_CODE1, JAE_DJ_CODE2, JAE_DJS_CODE2, \" +
\" JAE_DJ_CODE3, JAE_DJS_CODE3, JAE_DJ_CODE4, JAE_DJS_CODE4) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, \" +
\"        :11, :12, :13, :14, :15, :16, :17, :18, :19, :20, \" +
\"        :21, :22, :23, :24, :25, :26, :27)\";

// ==================== TradeBundutyM (IM-IF002) INSERT SQL ====================

// BUNDUTY INSERT (29개 컬럼)
final string SQL_EXIM002_BUNDUTY =
\"INSERT INTO BUNDUTY \" +
\"(BUN_KEY, BUN_S_CODE, BUN_S_SANO, BUN_S_JUS1, BUN_S_JUS2, BUN_S_SANG, BUN_S_NAME, \" +
\" BUN_Y_CODE, BUN_Y_SANO, BUN_Y_JUS1, BUN_Y_JUS2, BUN_Y_SANG, BUN_Y_NAME, BUN_HSCODE, \" +
\" BUN_Y_DATE, BUN_PUM_01, BUN_PUM_02, BUN_PUM_03, BUN_PUM_04, BUN_KJ_GUM, BUN_FOB, \" +
\" BUN_MULDAN, BUN_MULYAN, BUN_CHECK, BUN_GUN_NO, BUN_WRKDAY, BUN_USERID, BUN_WGHT, BUN_KJ_COD) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, \" +
\"        :11, :12, :13, :14, :15, :16, :17, :18, :19, :20, \" +
\"        :21, :22, :23, :24, :25, :26, :27, :28, :29)\";

// BUNITEM INSERT (17개 컬럼)
final string SQL_EXIM002_BUNITEM =
\"INSERT INTO BUNITEM \" +
\"(BUN_KEY, BUN_SEQ_NO, BUN_PUMCOD, BUN_S_CODE, BUN_HSCODE, BUN_PUM_01, BUN_PUM_02, \" +
\" BUN_PUM_03, BUN_PUM_04, BUN_Y_DATE, BUN_KJ_GUM, BUN_FOB, BUN_MULDAN, BUN_MULYAN, \" +
\" YANG_J_COD, BUN_WGHT, BUN_GUN_NO) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, \" +
\"        :11, :12, :13, :14, :15, :16, :17)\";

// ==================== TradeJajaeM (IF-DUTY-003) INSERT SQL ====================

// JAJAE_M INSERT (10개 컬럼)
final string SQL_DUTY004_JAJAE_M =
\"INSERT INTO JAJAE_M \" +
\"(JAJ_CODE, JAJ_S_CODE, JAJ_HSCODE, JAJ_GUKUK1, JAJ_GUKUK2, \" +
\" JAJ_GUKUK3, JAJ_GUKUK4, JAJ_GUKUK5, JAJ_GUKUK6, JAJ_DAN) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10)\";

// ==================== TradeExpmst (IM-IF005) INSERT SQL ====================

// EXPMST INSERT (95개 컬럼)
final string SQL_IM005_EXPMST =
\"INSERT INTO EXPMST \" +
\"(DEC_KEY, DEC_BUHO, DEC_KEY1, DEC_KEY2, DEC_CHK_D, DEC_SENDGU, DEC_EXSANG, DEC_EX_GU, \" +
\" DEC_EXCUSN, DEC_EX_SEQ, DEC_GOSANG, DEC_GOCUSN, DEC_GOADD1, DEC_GOADD2, DEC_GO_ZIP, \" +
\" DEC_GONAME, DEC_GOSANO, DEC_GO_SEQ, DEC_MASANG, DEC_MACUSN, DEC_MASANO, DEC_MA_SEQ, \" +
\" DEC_MA_ZIP, DEC_IND_GP, DEC_BYSANG, DEC_BYBUHO, DEC_SIN_C1, DEC_SIN_C2, DEC_SINDAY, \" +
\" DEC_SIN_GU, DEC_GUM_GU, DEC_GRE_GU, DEC_GRE_JC, DEC_KJ_COD, DEC_INDO_C, DEC_ISOCOD, \" +
\" DEC_ISONA, DEC_JUKJEH, DEC_JH_GU, DEC_US_SC, DEC_US_YC, DEC_MADAY, DEC_MULZIP, \" +
\" DEC_MULADD, DEC_MULSN, DEC_IN_BWH, DEC_IN_NO, DEC_LC_NO, DEC_OLD_GU, DEC_WW_C, \" +
\" DEC_DUTY_GB, DEC_IMSI_YN, DEC_BANSONG, DEC_KP_YN, DEC_TG_N, DEC_TG_C, DEC_TPO_N, \" +
\" DEC_TPO_C, DEC_KJ_K_C, DEC_USDHAN, DEC_HWAYUL, DEC_KJ_K_N, DEC_TS_KRW, DEC_TS_USD, \" +
\" DEC_UNIM_C, DEC_UNIM_N, DEC_UNIM, DEC_INSU_C, DEC_INSU_N, DEC_INSURE, DEC_CONT_GB, \" +
\" DEC_MRN_YN, DEC_CAR_NO, DEC_UCR_NO, DEC_USNAME, DEC_USDAY1, DEC_USDAY2, DEC_LINE_C, \" +
\" DEC_LINE_N, DEC_SHIP_N, DEC_DEPDAY, DEC_BWH_CD, DEC_KRMK01, DEC_KRMK02, DEC_KRMK03, \" +
\" DEC_KRMK04, DEC_KRMK05, DEC_KRMK06, DEC_KRMK07, DEC_KRMK08, DEC_KRMK09, DEC_KRMK10, \" +
\" DEC_REQ_NO, DEC_TRANSU, DEC_PASDAY) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, \" +
\"        :11, :12, :13, :14, :15, :16, :17, :18, :19, :20, \" +
\"        :21, :22, :23, :24, :25, :26, :27, :28, :29, :30, \" +
\"        :31, :32, :33, :34, :35, :36, :37, :38, :39, :40, \" +
\"        :41, :42, :43, :44, :45, :46, :47, :48, :49, :50, \" +
\"        :51, :52, :53, :54, :55, :56, :57, :58, :59, :60, \" +
\"        :61, :62, :63, :64, :65, :66, :67, :68, :69, :70, \" +
\"        :71, :72, :73, :74, :75, :76, :77, :78, :79, :80, \" +
\"        :81, :82, :83, :84, :85, :86, :87, :88, :89, :90, \" +
\"        :91, :92, :93, :94, :95)\";

// EXPSUB INSERT (26개 컬럼)
final string SQL_IM005_EXPSUB =
\"INSERT INTO EXPSUB \" +
\"(DEC_KEY, DEC_BUHO, DEC_KEY1, DEC_KEY2, DEC_LINENO, DEC_HS_NO, DEC_GUE_N1, DEC_GUE_N2, \" +
\" DEC_MODEL, DEC_SG_N, DEC_SG_C, DEC_S_KRW, DEC_S_PAI, DEC_PO_N, DEC_PO_COD, DEC_SU_N, \" +
\" DEC_SU_C, DEC_IMP_NO, DEC_IMPRAN, DEC_P_COD, DEC_ATT_YN, DEC_WSJ_NO, DEC_WSJ_GG, \" +
\" DEC_WSJ_PO, DEC_WSJ_BG, DEC_FTA_CD) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, \" +
\"        :11, :12, :13, :14, :15, :16, :17, :18, :19, :20, \" +
\"        :21, :22, :23, :24, :25, :26)\";

// EXPSUB_DETAIL INSERT (21개 컬럼)
final string SQL_IM005_EXPSUB_DETAIL =
\"INSERT INTO EXPSUB_DETAIL \" +
\"(DEC_KEY, DEC_BUHO, DEC_KEY1, DEC_KEY2, DEC_LINENO, DEC_SEQ, DEC_GUEKE1, DEC_GUEKE2, \" +
\" DEC_GUEKE3, DEC_GUEKE4, DEC_GUEKE5, DEC_GUEKE6, DEC_GUEKE7, DEC_GUEKE8, DEC_SBUN1, \" +
\" DEC_SBUN2, DEC_SU_N, DEC_SU_C, DEC_DANGA, DEC_AMOUNT, DEC_JAECOD) \" +
\"VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9, :10, \" +
\"        :11, :12, :13, :14, :15, :16, :17, :18, :19, :20, :21)\";

// ==================== EX-IF008 CREADVSHInput SELECT SQL ====================

// ZCREADV_MASTER SELECT (헤더) - 139개 컬럼
final string SQL_CREADVSH_EX008_SEL =
        \"SELECT \" +
        \"Sn, Compid, Rcvcode, Rcvsubcode, Sendcode, \" +
        \"Sendname, Sendsubcode, Docnm, Doccd, Docidt, \" +
        \"Docfnctcd, Docresptycd, Credadvnotidt, Rmitdt, Postdt, \" +
        \"Execdt, Addrefidt, Paydtaildesctxt1, Paydtaildesctxt2, Paydtaildesctxt3, \" +
        \"Paydtaildesctxt4, Paydtaildesctxt5, Rcvamtamtbasamt, Rcvamtamtbasamtcurr, Postamtamtbasamt, \" +
        \"Postamtamtbasamtcurr, Cvrtamtamtbasamt, Cvrtamtamtbasamtcurr, Cvrtamtamtcvrtamt, Cvrtamtamtcvrtamtcurr, \" +
        \"Cvrtamtexchrtexchrtsrccurr, Cvrtamtexchrtexchrttgtcurr, Cvrtamtexchrtexchrtcalcrtnum, Cvrtamtexchrtexchrtissdt, Benebkaccnidt, \" +
        \"Benebkaccnhldnm1, Benebkaccnhldnm2, Benebkaccncurr, Benebkorgidt, Benebkorgrespagncd, \" +
        \"Benebkorgnm, Benebkbrannm, Ordbkaccnidt, Ordbkaccnhldnm1, Ordbkaccnhldnm2, \" +
        \"Ordbkaccncurr, Ordbkorgidt, Ordbkorgrespagncd, Ordbkorgnm, Ordbkbrannm, \" +
        \"Beneorgorgnm, Beneptorgorgceonm, Beneptaddraddrln1txt, Beneptaddraddrln2txt, Beneptaddraddrln3txt, \" +
        \"Applptorgorgnm, Applptorgorgceonm, Applptaddraddrln1txt, Applptaddraddrln2txt, Applptaddraddrln3txt, \" +
        \"Bksignptorgorgnm, Bksignptorgorgceonm, Bksignptptsignvaltxt, Ptinstptinstinstptcd1, Ptinstptinstinstptcd2, \" +
        \"Ptinstptinstinstdptcd1, Ptinstptinstinstdptcd2, Ptinstptinstothinfdesctxt11, Ptinstptinstothinfdesctxt21, Ptinstptinstothinfdesctxt31, \" +
        \"Ptinstptinstothinfdesctxt41, Ptinstptinstothinfdesctxt51, Ptinstptinstothinfdesctxt12, Ptinstptinstothinfdesctxt22, Ptinstptinstothinfdesctxt32, \" +
        \"Ptinstptinstothinfdesctxt42, Ptinstptinstothinfdesctxt52, Addchrgaddchrgsetlcd1, Addchrgaddchrgsetlcd2, Addchrgaddchrgsetlcd3, \" +
        \"Addchrgaddchrgsetlcd4, Addchrgaddchrgsetlcd5, Addchrgaddchrgtotamtcurr1, Addchrgaddchrgtotamtcurr2, Addchrgaddchrgtotamtcurr3, \" +
        \"Addchrgaddchrgtotamtcurr4, Addchrgaddchrgtotamtcurr5, Addchrgaddchrgtotamt1, Addchrgaddchrgtotamt2, Addchrgaddchrgtotamt3, \" +
        \"Addchrgaddchrgtotamt4, Addchrgaddchrgtotamt5, Requdocurequdocucd1, Requdocurequdocucd2, Requdocurequdocucd3, \" +
        \"Requdocurequdocucd4, Requdocurequdocucd5, Requdocurequdocucd6, Requdocurequdocucd7, Requdocurequdocucd8, \" +
        \"Requdocurequdocucd9, Requdocurequdocucd10, Requdocurequdocurefidt1, Requdocurequdocurefidt2, Requdocurequdocurefidt3, \" +
        \"Requdocurequdocurefidt4, Requdocurequdocurefidt5, Requdocurequdocurefidt6, Requdocurequdocurefidt7, Requdocurequdocurefidt8, \" +
        \"Requdocurequdocurefidt9, Requdocurequdocurefidt10, Requdocurequdocuaddrefidt1, Requdocurequdocuaddrefidt2, Requdocurequdocuaddrefidt3, \" +
        \"Requdocurequdocuaddrefidt4, Requdocurequdocuaddrefidt5, Requdocurequdocuaddrefidt6, Requdocurequdocuaddrefidt7, Requdocurequdocuaddrefidt8, \" +
        \"Requdocurequdocuaddrefidt9, Requdocurequdocuaddrefidt10, Requdocurequdocuissdt1, Requdocurequdocuissdt2, Requdocurequdocuissdt3, \" +
        \"Requdocurequdocuissdt4, Requdocurequdocuissdt5, Requdocurequdocuissdt6, Requdocurequdocuissdt7, Requdocurequdocuissdt8, \" +
        \"Requdocurequdocuissdt9, Requdocurequdocuissdt10  \" + 
//         \"Erp_status, Insert_date, \" +
//         \"Edi_status, Edi_date, Eai_status, Eai_date \" +
        \" FROM CREADV \" +
        \"WHERE PISTAT = ?\";

// ZCREADV_DETAIL SELECT (아이템) - JOIN, 12개 컬럼
final string SQL_CREADVSHSUB_EX008_SEL =
        \"SELECT \" +
        \"s.Sn, s.Subsn, s.Varientid, s.Addchrgchrgchrgtycd, s.Addchrgchrgchrgbasamt, \" +
        \"s.Addchrgchrgchrgbasamtcurr, s.Addchrgchrgchrgamt, s.Addchrgchrgchrgamtcurr, s.Addchrgchrgexchrtsrccurr, s.Addchrgchrgexchrttgtcurr, \" +
        \"s.Addchrgchrgexchrtcalcrtnum, s.Addchrgchrgexchrtissdt \" +
        \"FROM CREADVSUB s, CREADV m \" +
        \"WHERE s.Sn = m.Sn \" +
        \"AND m.PISTAT = ?\";

final string SQL_CREADVSH_EX008_UP = 
        \"UPDATE CREADV \" +
        \" SET PISTAT = ?, \" +
        \" PIDATE = ?, \" +
        \" PITIME = ? \" +  
        \" WHERE SN = ?\";
        
final string SQL_CREADVSH_EX008_RESULT =
\"UPDATE CREADV \" +
\"   SET PICODE = ?, \" +
\"       PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE SN = ?\";        

// ==================== EX-IF010 FINBILInput SQL ====================

// ZFINBIL_MASTER SELECT (헤더) - 108개 컬럼
final string SQL_FINBIL_EX010_SEL =
\"SELECT \" +
\"Sn, Compid, Rcvcode, Rcvsubcode, Sendcode, \" +
\"Sendsubcode, Sendname, Docnm, Doccd, Docidt, \" +
\"Docfnctcd, Docresptycd, Docusgcd, Docusgdesctxt, Lettofcredrefcd, \" +
\"Lettofcredrefidt, Appidt, Bkrefidt, Addrefidt, Tracdt, \" +
\"Notifdt, Paytrmtycd, Paytrm, Negodfccd, Renegocd, \" +
\"Addinfotxt1, Addinfotxt2, Addinfotxt3, Addinfotxt4, Addinfotxt5, \" +
\"Negobkorgidt, Negobkorgnm, Negobkbranorgnm, Custrptorgnm, Custrptorgceonm, \" +
\"Custrptaddrln1txt, Custrptaddrln2txt, Custrptaddrln3txt, Bksignptorgnm, Bksignptorgceonm, \" +
\"Bksignptsignvaltxt, Bilamttycd11, Bilamtfobrtnume11, Bilamtgurrtnume11, Bilamtbasamt11, \" +
\"Bilamtbasamtcurr11, Bilamtcnvamt11, Bilamtcnvamtcurr11, Exchrtcalrtnume11, Bilamttycd12, \" +
\"Bilamtfobrtnume12, Bilamtgurrtnume12, Bilamtbasamt12, Bilamtbasamtcurr12, Bilamtcnvamt12, \" +
\"Bilamtcnvamtcurr12, Exchrtcalrtnume12, Bilamttycd13, Bilamtfobrtnume13, Bilamtgurrtnume13, \" +
\"Bilamtbasamt13, Bilamtbasamtcurr13, Bilamtcnvamt13, Bilamtcnvamtcurr13, Exchrtcalrtnume13, \" +
\"Bilamttycd14, Bilamtfobrtnume14, Bilamtgurrtnume14, Bilamtbasamt14, Bilamtbasamtcurr14, \" +
\"Bilamtcnvamt14, Bilamtcnvamtcurr14, Exchrtcalrtnume14, Bilamttycd15, Bilamtfobrtnume15, \" +
\"Bilamtgurrtnume15, Bilamtbasamt15, Bilamtbasamtcurr15, Bilamtcnvamt15, Bilamtcnvamtcurr15, \" +
\"Exchrtcalrtnume15, Addcharsettcd1, Addcharfinamt1, Addcharfinamtcurr1, Addchartotamt1, \" +
\"Addchartotamtcurr1, Addcharsettcd2, Addcharfinamt2, Addcharfinamtcurr2, Addchartotamt2, \" +
\"Addchartotamtcurr2, Addcharsettcd3, Addcharfinamt3, Addcharfinamtcurr3, Addchartotamt3, \" +
\"Addchartotamtcurr3, Addcharsettcd4, Addcharfinamt4, Addcharfinamtcurr4, Addchartotamt4, \" +
\"Addchartotamtcurr4 \" + 
// \"If_flag, Erp_status, Insert_date, Edi_status, \" +
// \"Edi_date, Eai_status, Eai_date \" +
\"FROM FINBIL \" +
\"WHERE PISTAT = ?\";

// ZFINBIL_DETAIL SELECT (아이템) - JOIN, 14개 컬럼
final string SQL_FINBILSUB_EX010_SEL =
\"SELECT \" +
\"s.Sn, s.Subsn, s.Varientcode, s.Varientid, s.Addcharidt, \" +
\"s.Addchartycd, s.Addcharrtnume, s.Addcharbasamt, s.Addcharbasamtcurr, s.Addcharamt, \" +
\"s.Addcharamtcurr, s.Addcharaplddaysnume, s.Addcharapldperidtcd, s.Addcharexchrtcalrtnume \" +
\"FROM FINBILSUB s, FINBIL m \" +
\"WHERE s.Sn = m.Sn \" +
\"AND m.PISTAT = ?\";

// ==================== 요청 시 UPDATE (R → P) ====================
final string SQL_FINBIL_EX010_UP =
\"UPDATE FINBIL \" +
\"   SET PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE SN = ?\";

// ==================== 응답 시 UPDATE (P → S/R) ====================
final string SQL_FINBIL_EX010_RESULT =
\"UPDATE FINBIL \" +
\"   SET PICODE = ?, \" +
\"       PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE SN = ?\";

// ==================== EX-IF011 GENRESInput SQL ====================

// ZGENRES_MASTER SELECT (헤더) - 35개 컬럼
final string SQL_GENRESSH_EX011_SEL =
\"SELECT \" +
\"Sn, Compid, Sendcode, Sendsubcode, Sendname, \" +
\"Rcvcode, Rcvsubcode, Rcvname, Docnm, Doccd, \" +
\"Docidt, Docfnctcd, Docresptycd, Docsnddt, Rcptorgnm1, \" +
\"Rcptorgnm2, Rcptorgnm3, Sndptorgnm1, Sndptorgnm2, Sndptorgnm3, \" +
\"Docrcidt, Docsndidt, Othrefidt, Refdocnm1, Refdocnm2, \" +
\"Refdocnm3, Refdocnm4, Refdocnm5 \" +
\"FROM GENRES \" +
\"WHERE PISTAT = ?\";

// ZGENRESFTX_DETAIL SELECT (아이템) - JOIN, 6개 컬럼
final string SQL_GENRESSHFTX_EX011_SEL =
\"SELECT \" +
\"s.Sn, s.Ftxsn, s.Varientcode, s.Varientid, s.Fdesc, \" +
\"s.Desclen \" +
\"FROM GENRESFTX s, GENRES m \" +
\"WHERE s.Sn = m.Sn \" +
\"AND m.PISTAT = ?\";

// ==================== 요청 시 UPDATE (R → P) ====================
final string SQL_GENRESSH_EX011_UP =
\"UPDATE GENRES \" +
\"   SET PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE SN = ?\";

// ==================== 응답 시 UPDATE (P → S/R) ====================
final string SQL_GENRESSH_EX011_RESULT =
\"UPDATE GENRES \" +
\"   SET PICODE = ?, \" +
\"       PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE SN = ?\";

// ==================== IM-IF003 RES381Input SQL ====================

// ZRES381_SH SELECT (8개 컬럼)
final string SQL_ZRES381_IMIF003_SEL =
\"SELECT \" +
\"RES_KEY, RES_S_SANG, RES_S_NAME, RES_BANK_C, \" +
\"RES_G_DATE, RES_T_DATE, RES_ONLINE, RES_JI_GUM \" +
\"FROM ZRES381_SH \" +
\"WHERE PISTAT = ?\";

// ==================== 요청 시 UPDATE (R → P) ====================
final string SQL_ZRES381_IMIF003_UP =
\"UPDATE ZRES381_SH \" +
\"   SET PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE RES_KEY = ?\";

// ==================== 응답 시 UPDATE (응답 전용) ====================
final string SQL_ZRES381_IMIF003_RESULT =
\"UPDATE ZRES381_SH \" +
\"   SET PICODE = ?, \" +
\"       PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE RES_KEY = ?\";


// ==================== IM-IF006 IMPInput SQL ====================

// ZIMPMST SELECT (헤더, 112개 컬럼)
final string SQL_ZIMPMST_IMIF006_SEL =
\"SELECT \" +
\"MST_KEY, MST_BUHO, MST_KEY1, MST_KEY2, MST_CHK_D, \" +
\"MST_BODATE, MST_IMPSAN, MST_IMP_NO, MST_IMPGU, MST_NA_SAN, \" +
\"MST_NA_NAM, MST_TONGNO, MST_TEL_NO, MST_EMAIL, MST_SAUBNO, \" +
\"MST_SD_SEQ, MST_ZIP, MST_NA_AD1, MST_NA_AD2, MST_FWD_NM, \" +
\"MST_FWD_CD, MST_GONSA1, MST_GONSA2, MST_GON_NO, MST_GONCON, \" +
\"MST_SUPSAN, MST_SUP_NO, MST_SUPISO, MST_SINGO, MST_TONG_P, \" +
\"MST_GU_GU, MST_IMP_JO, MST_GYULJE, MST_JINGSU, MST_CAR_NO, \" +
\"MST_SHIP_N, MST_CON_SE, MST_GUM_CO, MST_WEICHI, MST_SEGUAN, \" +
\"MST_GUA, MST_IMDATE, MST_BANIB, MST_JUK_NO, MST_DO_NO, \" +
\"MST_MBL_NO, MST_B_L_NO, MST_BL_BUN, MST_SAYUCD, MST_SAYUGT, \" +
\"MST_UN_SU, MST_UN_YO, MST_USCODE, MST_USE_SG, MST_USEDAY, \" +
\"MST_USETIM, MST_TUKSON, MST_S_C_CD, MST_PO_COU, MST_JONGRU, \" +
\"MST_CHONG, MST_CO_YN, MST_PRI_YN, MST_VAL_NO, MST_TONG_J, \" +
\"MST_HWAYUL, MST_GUM, MST_INDO, MST_PRI_SY, MST_UNIM_K, \" +
\"MST_SINNGO, MST_GO_KRW, MST_GA_KRW, MST_SINGOG, MST_HU_DAN, \" +
\"MST_MUD_NO, MST_GOLD_YN, MST_KP_YN, MST_GUA_WO, MST_GUA_MI, \" +
\"MST_GUANSE, MST_TUKSO, MST_GYOTON, MST_JUSAE, MST_GYOYUK, \" +
\"MST_NONGTU, MST_BU_GUA, MST_BUGASE, MST_BU_MYN, MST_MISINGO, \" +
\"MST_TOTAL, MST_KRMKC1, MST_KRMKC2, MST_KRMKC3, MST_KRMK6, \" +
\"MST_KRMK7, MST_KRMK8, MST_KRMK9, MST_KRMK1, MST_KRMK2, \" +
\"MST_KRMK3, MST_KRMK4, MST_KRMK5, MST_CHONRA, MST_EC_DIV, \" +
\"MST_SEL_NM, MST_SEL_CD, MST_ACT_NM, MST_ACT_CD, MST_AGE_NM, \" +
\"MST_AGE_CD, MST_SURI_D \" +
\"FROM IMPMST \" +
\"WHERE PISTAT = ?\";

// ZIMPSUB SELECT (아이템, 61개 컬럼, JOIN)
final string SQL_ZIMPSUB_IMIF006_SEL =
\"SELECT \" +
\"s.MST_KEY, s.MST_BUHO, s.MST_KEY1, s.MST_KEY2, s.MST_LINENO, \" +
\"s.MST_SEB_NO, s.MST_GUA_GU, s.MST_PNAME, s.MST_SPNAME, s.MST_GUAN_G, \" +
\"s.MST_GUA_YU, s.MST_DAN_SE, s.MST_IKM_GU, s.MST_IKM_YU, s.MST_MDLCOD, \" +
\"s.MST_MODEL, s.MST_ATT_YN, s.MST_T_C_S, s.MST_GUA_WO, s.MST_GUA_MI, \" +
\"s.MST_SUN_RY, s.MST_SUN_DA, s.MST_SURYAN, s.MST_SU_DAN, s.MST_SH_GI1, \" +
\"s.MST_SH_GI2, s.MST_SH_GI3, s.MST_DOC_NO, s.MST_WSJ_NO, s.MST_WSJ_NA, \" +
\"s.MST_WSJ_GJ, s.MST_WSJ_PO, s.MST_WSJ_BA, s.MST_WSJ_MJ, s.MST_PUM_CD, \" +
\"s.MST_YEBI1, s.MST_GUNGU, s.MST_PROD_MAT, s.MST_PROD_RAN, s.MST_INSP_GB, \" +
\"s.MST_MULYAN, s.MST_MUL_DA, s.MST_GB_GU, s.MST_GB_NO, s.MST_GAM_YU, \" +
\"s.MST_GAM_AK, s.MST_SAEAK, s.MST_NAE_GU, s.MST_NAE_NO, s.MST_T_G_NO, \" +
\"s.MST_NAE_YU, s.MST_NAE_AK, s.MST_BU_GU, s.MST_BU_AK, s.MST_GAM_BU, \" +
\"s.MST_GUA_PO, s.MST_MYU_PO, s.MST_GYO_GU, s.MST_GYO_AK, s.MST_NON_GU, \" +
\"s.MST_NON_AK \" +
\"FROM IMPSUB s, IMPMST m \" +
\"WHERE s.MST_KEY = m.MST_KEY \" +
\"AND m.PISTAT = ?\";

// ZIMPSUB_DETAIL SELECT (상세, 20개 컬럼, JOIN)
final string SQL_ZIMPSUBDTL_IMIF006_SEL =
\"SELECT \" +
\"d.MST_KEY, d.MST_LINENO, d.MST_GUE_NO, d.MST_BUHO, d.MST_KEY1, \" +
\"d.MST_KEY2, d.MST_GUEKE1, d.MST_GUEKE2, d.MST_GUEKE3, d.MST_GUEKE4, \" +
\"d.MST_GUEKE5, d.MST_SBUN1, d.MST_SBUN2, d.MST_SBUN3, d.MST_SU_N, \" +
\"d.MST_SU_C, d.MST_DANGA, d.MST_AMOUNT, d.MST_REP_NO, d.MST_GUE_CD \" +
\"FROM IMPSUB_DETAIL d, IMPMST m \" +
\"WHERE d.MST_KEY = m.MST_KEY \" +
\"AND m.PISTAT = ?\";

// ==================== 요청 시 UPDATE (R → P) ====================
final string SQL_ZIMPMST_IMIF006_UP =
\"UPDATE ZIMPMST \" +
\"   SET PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE MST_KEY = ?\";

// ==================== 응답 시 UPDATE (응답 전용) ====================
final string SQL_ZIMPMST_IMIF006_RESULT =
\"UPDATE ZIMPMST \" +
\"   SET PICODE = ?, \" +
\"       PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE MST_KEY = ?\";

// ==================== EX-IF012 PCRLICInput SQL ====================

// PCRLIC SELECT (헤더, 67개 컬럼)
final string SQL_PCRLIC_EXIF012_SEL =
\"SELECT \" +
\"SN, COMPID, SENDCODE, SENDSUBCODE, SENDNAME, \" +
\"RCVCODE, RCVSUBCODE, DOCNM, DOCCD, BFOMOFPURORDIDT, \" +
\"DOCIDT, DOCFNCTCD, DOCRESPTYCD, APPLPTORGNM, APPLPTORGCEONM, \" +
\"APPLPTORGIDT, APPLPTADDRLN1TXT, APPLPTADDRLN2TXT, APPLPTADDRLN3TXT, SPLRPTORGNM, \" +
\"SPLRPTORGCEONM, SPLRPTORGIDT, SPLRPTADDRLN1TXT, SPLRPTADDRLN2TXT, SPLRPTADDRLN3TXT, \" +
\"MATDOMORFONTYIDT, MATDOMORFONDSC, SMYTOTQTY, SMYTOTQTYUNIT, SMYTOTAMTCURR, \" +
\"SMYTOTAMT, SMYTOTFONAMTCURR, SMYTOTFONAMT, SMYALLOWCHARIND, SMYALLOWCHARAMTCURR1, \" +
\"SMYALLOWCHARAMT1, SMYALLOWCHARAMTCURR2, SMYALLOWCHARAMT2, SMYPURCONFISSDESCTXT1, SMYPURCONFISSDESCTXT2, \" +
\"SMYPURCONFISSDESCTXT3, SMYPURCONFISSDESCTXT4, SMYPURCONFISSDESCTXT5, SMYPURCONFISSDESCTXT6, SMYPURCONFISSDESCTXT7, \" +
\"SMYPURCONFISSDESCTXT8, SMYPURCONFISSDESCTXT9, SMYPURCONFISSDESCTXT10, SMYPURCONFISSDESCTXT11, SMYPURCONFISSDESCTXT12, \" +
\"SMYPURCONFISSDESCTXT13, SMYPURCONFISSDESCTXT14, SMYPURCONFISSDESCTXT15, SMYPURCONFISSIDT, PURCONFDT, \" +
\"SMYORGAPPIDT, SMYCONFBKORGIDT, SMYCONFBKORGNM, SMYCONFBKBRANORGNM, SMYISSBKORGIDT, \" +
\"SMYISSBKORGNM, SMYISSBKBRANORGNM, SMYBKSIGNPTORGNM, SMYBKSIGNPTORGCEONM, SMYBKSIGNPTVALTXT \" +
\"FROM PCRLIC \" +
\"WHERE PISTAT = ?\";

// PCRLICLITEM SELECT (아이템, 32개 컬럼, JOIN)
final string SQL_PCRLICLITEM_EXIF012_SEL =
\"SELECT \" +
\"i.SN, i.ITMSN, i.ITMCD, i.HSCD, i.ITMNM1, \" +
\"i.ITMNM2, i.ITMNM3, i.ITMNM4, i.ITMNM5, i.LNITMNTDESCTXT1, \" +
\"i.LNITMNTDESCTXT2, i.LNITMNTDESCTXT3, i.LNITMNTDESCTXT4, i.LNITMNTDESCTXT5, i.UNTPRCAMT, \" +
\"i.LNITMBSPRCBSQTYUNIT, i.LNITMBSPRCBSQTY, i.QTYUNIT, i.QTY, i.AMTCURR, \" +
\"i.AMT, i.ITMPURCDT, i.LNITMFRGAMTCURR, i.LNITMFRGAMT, i.LNITMFRGBSAMTCURR, \" +
\"i.LNITMFRGBSAMT, i.LNITMALLCHARINDI, i.LNITMALLCHARAMTCURR, i.LNITMALLCHARAMT, i.LNITMALLCHARUSDAMTCURR, \" +
\"i.LNITMALLCHARUSDAMT \" +
\"FROM PCRLICLITEM i, PCRLIC h \" +
\"WHERE i.SN = h.SN \" +
\"AND h.PISTAT = ?\";

// PCRLICBASDOC SELECT (기초문서, 22개 컬럼, JOIN)
final string SQL_PCRLICBASDOC_EXIF012_SEL =
\"SELECT \" +
\"d.SN, d.BASDOCSN, d.SMYREFINFODOCCD, d.SMYREFINFODOCIDT, d.SMYREFINFOCLASIDHSIDT, \" +
\"d.ITMCD, d.SMYREFINFOITMNM1, d.SMYREFINFOITMNM2, d.SMYREFINFOITMNM3, d.SMYREFINFOITMNM4, \" +
\"d.SMYREFINFOITMNM5, d.SMYREFINFOLETTOFCREDAMTCURR, d.SMYREFINFOLETTOFCREDAMT, d.SMYREFINFOLETTOFCREDEFFDT, d.SMYREFINFOSHPMSHIPDT, \" +
\"d.NEWMODYN, d.ISUENUM, d.BASDOCREMAMTCURR, d.BASDOCREMAMT, d.BASDOCUSEAMTCURR, \" +
\"d.BASDOCUSEAMT \" +
\"FROM PCRLICBASDOC d, PCRLIC h \" +
\"WHERE d.SN = h.SN \" +
\"AND h.PISTAT = ?\";

// PCRLICBASDOCFTX SELECT (기초문서 추가정보, 7개 컬럼, JOIN)
final string SQL_PCRLICBASDOCFTX_EXIF012_SEL =
\"SELECT \" +
\"f.SN, f.BASDOCSN, f.FTXSN, f.VARIENTCODE, f.VARIENTID, \" +
\"f.FDESC, f.DESCLEN \" +
\"FROM PCRLICBASDOCFTX f, PCRLIC h \" +
\"WHERE f.SN = h.SN \" +
\"AND h.PISTAT = ?\";

// PCRLICLITEMFTX SELECT (아이템 추가정보, 7개 컬럼, JOIN)
final string SQL_PCRLICIFX_EXIF012_SEL =
\"SELECT \" +
\"x.SN, x.ITMSN, x.FTXSN, x.VARIENTCODE, x.VARIENTID, \" +
\"x.FDESC, x.DESCLEN \" +
\"FROM PCRLICLITEMFTX                                                                                                                                                                                                                                                                                                                                                                                                                    x, PCRLIC h \" +
\"WHERE x.SN = h.SN \" +
\"AND h.PISTAT = ?\";

// ==================== 요청 시 UPDATE (R → P) ====================
final string SQL_PCRLIC_EXIF012_UP =
\"UPDATE PCRLIC \" +
\"   SET PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE SN = ?\";

// ==================== 응답 시 UPDATE (응답 전용) ====================
final string SQL_PCRLIC_EXIF012_RESULT =
\"UPDATE PCRLIC \" +
\"   SET PICODE = ?, \" +
\"       PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ?, \" +
\"       PIMESG = ? \" +
\" WHERE SN = ?\";

// ==================== EX-IF009 DEBADVInput SQL ====================

// ZDEBADV_IF_SH SELECT (헤더, 152개 컬럼)
final string SQL_ZDEBADV_EXIF009_SEL =
\"SELECT \" +
\"SN, COMPID, SENDCODE, SENDSUBCODE, SENDNAME, \" +
\"RCVCODE, RCVSUBCODE, RCVNAME, DOCNM, DOCCD, \" +
\"DOCIDT, DOCFNCTCD, DOCRESPTYCD, DBTADVNOTIDT, EXECDT, \" +
\"PSTDT, VALDT, ADDREFIDT, PAYREQRESTYCD, PAYDTLDESCTXT1, \" +
\"PAYDTLDESCTXT2, PAYDTLDESCTXT3, PAYDTLDESCTXT4, PAYDTLDESCTXT5, PSAMTBASAMT, \" +
\"PSAMTBASAMTCURR, PSAMTEXCRRTSRCCURR, PSAMTEXCRRTTRGTCURR, PSAMTEXCRRTCALRTNM, PSAMTEXCRRTISSDT, \" +
\"PSAMTDOCUREFCD, PSAMTDOCUREFIDT, PSAMTACCNTID, KRPSAMTBASAMT, KRPSAMTBASAMTCURR, \" +
\"KRPSAMTEXCRRTSRCCURR, KRPSAMTEXCRRTTRGTCURR, KRPSAMTEXCRRTCALRTNM, KRPSAMTEXCRRTISSDT, KRPSAMTDOCREFCD, \" +
\"KRPSAMTDOCREFID, KRPSAMTACCNTID, CNVAMTBASAMT, CNVAMTBASAMTCURR, CNVAMTCNVAMT, \" +
\"CNVAMTCNVAMTCURR, CNVAMTEXCHRTSRCCURR, CNVAMTEXCHRTTGTCURR, CNVAMTEXCHRTCALCRTNUM, CNVAMTEXCHRTISSDT, \" +
\"ORDBKACOUIDT, ORDBKACOUHLDNM1, ORDBKACOUHLDNM2, ORDBKACOUCURR, ORDBKORGIDT, \" +
\"ORKBKORGRSPAGNCD, ORDBKORGNM, ORDBKBRANORGNM, BENEBKACOUIDT, BENEBKACOUHLDNM1, \" +
\"BENEBKACOUHLDNM2, BENEBKACOUCURR, BENEBKORGIDT, BENEBKORGRSPAGNCD, BENEBKORGNM, \" +
\"BENEBKBRANORGNM, APPLPTORGNM, APPLPTORGCEONM, APPLPTORGCEONM2, APPLPTADDRLN1TXT, \" +
\"APPLPTADDRLN2TXT, APPLPTADDRLN3TXT, BENEPTORGNM, BENEPTORGCEONM, BENEPTORGCEONM2, \" +
\"BENEPTADDRLN1TXT, BENEPTADDRLN2TXT, BENEPTADDRLN3TXT, BKSIGNPTORGNM, BKSIGNPTORGCEONM, \" +
\"BKSIGNPTVALTXT, PTINSTINSTIPTCD1, PTINSTOTHINFDESCTXT11, PTINSTOTHINFDESCTXT21, PTINSTOTHINFDESCTXT31, \" +
\"PTINSTOTHINFDESCTXT41, PTINSTOTHINFDESCTXT51, PTINSTINSTIPTCD2, PTINSTOTHINFDESCTXT12, PTINSTOTHINFDESCTXT22, \" +
\"PTINSTOTHINFDESCTXT32, PTINSTOTHINFDESCTXT42, PTINSTOTHINFDESCTXT52, ADDCHARSETTCD1, ADDCHARTOTAMT1, \" +
\"ADDCHARTOTAMTCURR1, ADDCHARSETTCD2, ADDCHARTOTAMT2, ADDCHARTOTAMTCURR2, ADDCHARSETTCD3, \" +
\"ADDCHARTOTAMT3, ADDCHARTOTAMTCURR3, ADDCHARSETTCD4, ADDCHARTOTAMT4, ADDCHARTOTAMTCURR4, \" +
\"ADDCHARSETTCD5, ADDCHARTOTAMT5, ADDCHARTOTAMTCURR5, REQDOCUCD1, REQDOCUREFIDT1, \" +
\"REQDOCUADDREFIDT1, REQDOCUISSDT1, REQDOCUCD2, REQDOCUREFIDT2, REQDOCUADDREFIDT2, \" +
\"REQDOCUISSDT2, REQDOCUCD3, REQDOCUREFIDT3, REQDOCUADDREFIDT3, REQDOCUISSDT3, \" +
\"REQDOCUCD4, REQDOCUREFIDT4, REQDOCUADDREFIDT4, REQDOCUISSDT4, REQDOCUCD5, \" +
\"REQDOCUREFIDT5, REQDOCUADDREFIDT5, REQDOCUISSDT5, REQDOCUCD6, REQDOCUREFIDT6, \" +
\"REQDOCUADDREFIDT6, REQDOCUISSDT6, REQDOCUCD7, REQDOCUREFIDT7, REQDOCUADDREFIDT7, \" +
\"REQDOCUISSDT7, REQDOCUCD8, REQDOCUREFIDT8, REQDOCUADDREFIDT8, REQDOCUISSDT8, \" +
\"REQDOCUCD9, REQDOCUREFIDT9, REQDOCUADDREFIDT9, REQDOCUISSDT9, REQDOCUCD10, \" +
\"REQDOCUREFIDT10, REQDOCUADDREFIDT10, REQDOCUISSDT10, PTINSTPTINSTINSTDPTCD1, PTINSTPTINSTINSTDPTCD2 \" +
\"FROM DEBADV \" +
\"WHERE PISTAT = ?\";

// ZDEBADVSUB_IF_SH SELECT (아이템, 12개 컬럼, JOIN)
final string SQL_ZDEBADVSUB_EXIF009_SEL =
\"SELECT \" +
\"s.SN, s.SUBSN, s.VARIENTID, s.ADDCHARTYCD, s.ADDCHARBASAMT, \" +
\"s.ADDCHARBASAMTCURR, s.ADDCHARAMT, s.ADDCHARAMTCURR, s.ADDCHAREXCHRTSRCCURR, s.ADDCHAREXCHRTTGTCURR, \" +
\"s.ADDCHAREXCHRTCALCRTNUM, s.ADDCHAREXCHRTISSDT \" +
\"FROM DEBADVSUB s, DEBADV h \" +
\"WHERE s.SN = h.SN \" +
\"AND h.PISTAT = ?\";

// ==================== 요청 시 UPDATE (R → P) ====================
final string SQL_ZDEBADV_EXIF009_UP =
\"UPDATE DEBADV \" +
\"   SET PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE SN = ?\";

// ==================== 응답 시 UPDATE (응답 전용) ====================
final string SQL_ZDEBADV_EXIF009_RESULT =
\"UPDATE DEBADV \" +
\"   SET PICODE = ?, \" +
\"       PISTAT = ?, \" +
\"       PIDATE = ?, \" +
\"       PITIME = ? \" +
\" WHERE SN = ?\";

// EXIF013 SQL 쿼리 정의
final string SQL_EXIF013_SEL =
    \"SELECT \" +
    \"    TO_CHAR(SN) AS SN, \" +
    \"    TO_CHAR(IF_SEQ) AS IF_SEQ, \" +
    \"    'OANEGO_IF' AS TABLE_NAME, \" +
    \"    BPID, \" +                        // ✅ OANEGO_IF는 실제 컬럼
    \"    IF_FLAG, \" +
    \"    EDI_STATUS, \" +
    \"    EDI_DATE, \" +
    \"    EAI_STATUS, \" +
    \"    EAI_DATE \" +
    \"FROM OANEGO_IF \" +
    \"WHERE EAI_STATUS = ? \" +
    \"UNION ALL \" +
    \"SELECT \" +
    \"    TO_CHAR(SN) AS SN, \" +
    \"    TO_CHAR(IF_SEQ) AS IF_SEQ, \" +
    \"    'APPPCR_IF' AS TABLE_NAME, \" +
    \"    NULL AS BPID, \" +                // ✅ APPPCR_IF는 NULL 반환
    \"    IF_FLAG, \" +
    \"    EDI_STATUS, \" +
    \"    EDI_DATE, \" +
    \"    EAI_STATUS, \" +
    \"    EAI_DATE \" +
    \"FROM APPPCR_IF \" +
    \"WHERE EAI_STATUS = ? \";


final string SQL_EXIF013_UPDATE_OANEGO =
    \"UPDATE OANEGO_IF \" +
    \"   SET EAI_STATUS = ?, \" +
    \"       EAI_DATE = TO_CHAR(SYSDATE, 'YYYYMMDDHH24MISS') \" +
    \" WHERE SN = ? \" +
    \"   AND IF_SEQ = ? \";

final string SQL_EXIF013_UPDATE_APPPCR =
    \"UPDATE APPPCR_IF \" +
    \"   SET EAI_STATUS = ?, \" +
    \"       EAI_DATE = TO_CHAR(SYSDATE, 'YYYYMMDDHH24MISS') \" +
    \" WHERE SN = ? \" +
    \"   AND IF_SEQ = ? \";


// ==================== EX-IF014 CustomsDeclSend SQL ====================
final string SQL_EX014_EXPMST = 
    \"MERGE INTO REQ_EXPMST T \" +
    \"USING (SELECT \" +
    \"    :1 AS DEC_BUHO, :2 AS DEC_KEY1, :3 AS DEC_KEY2, :4 AS DEC_CHK_D, :5 AS DEC_KEY, \" +
    \"    :6 AS DEC_SENDGU, :7 AS DEC_SR_GU, :8 AS DEC_SCERR, :9 AS DEC_EX_COD, :10 AS DEC_EXSANG, \" +
    \"    :11 AS DEC_EXCUSN, :12 AS DEC_EX_SEQ, :13 AS DEC_EX_GU, :14 AS DEC_GO_COD, :15 AS DEC_GO_ZIP, \" +
    \"    :16 AS DEC_GOSANG, :17 AS DEC_GONAME, :18 AS DEC_GOSANO, :19 AS DEC_GO_SEQ, :20 AS DEC_GOCUSN, \" +
    \"    :21 AS DEC_GOADD1, :22 AS DEC_GOADD2, :23 AS DEC_ROAD_CD, :24 AS DEC_BUILD_CD, :25 AS DEC_MA_COD, \" +
    \"    :26 AS DEC_MA_ZIP, :27 AS DEC_MACUSN, :28 AS DEC_MASANG, :29 AS DEC_IND_GP, :30 AS DEC_BYBUHO, \" +
    \"    :31 AS DEC_BYSANG, :32 AS DEC_WW_C, :33 AS DEC_SIN_C1, :34 AS DEC_SIN_C2, :35 AS DEC_SINDAY, \" +
    \"    :36 AS DEC_SIN_GU, :37 AS DEC_GRE_GU, :38 AS DEC_GRE_JC, :39 AS DEC_KJ_COD, :40 AS DEC_ISOCOD, \" +
    \"    :41 AS DEC_ISONA, :42 AS DEC_JUKJEH, :43 AS DEC_JH_GU, :44 AS DEC_US_SC, :45 AS DEC_US_YC, \" +
    \"    :46 AS DEC_MADAY, :47 AS DEC_MULZIP, :48 AS DEC_MULSN, :49 AS DEC_LC_NO, :50 AS DEC_INV_NO, \" +
    \"    :51 AS DEC_FILENO1, :52 AS DEC_FILENO2, :53 AS DEC_TRANSU, :54 AS DEC_TG_N, :55 AS DEC_TG_C, \" +
    \"    :56 AS DEC_TPO_N, :57 AS DEC_TPO_C, :58 AS DEC_TS_KRW, :59 AS DEC_TS_USD, :60 AS DEC_INDO_C, \" +
    \"    :61 AS DEC_KJ_K_C, :62 AS DEC_KJ_K_N, :63 AS DEC_UNIM_C, :64 AS DEC_UNIM_N, :65 AS DEC_UNIM, \" +
    \"    :66 AS DEC_INSU_C, :67 AS DEC_INSU_N, :68 AS DEC_INSURE, :69 AS DEC_USNAME, :70 AS DEC_USDAY1, \" +
    \"    :71 AS DEC_USDAY2, :72 AS DEC_SND_GU, :73 AS DEC_SNDDAY, :74 AS DEC_REQ_NO, :75 AS DEC_PASDAY, \" +
    \"    :76 AS DEC_JUBSUD, :77 AS DEC_HWAYUL, :78 AS DEC_USDHAN, :79 AS DEC_WRKDAY, :80 AS DEC_USERID, \" +
    \"    :81 AS CRE_USER, :82 AS CRE_YMD, :83 AS CRE_TIME, :84 AS DEC_SJ_DAY, :85 AS DEC_IMSI_YN, \" +
    \"    :86 AS DEC_BANSONG, :87 AS DEC_MRN_YN, :88 AS DEC_CAR_NO, :89 AS DEC_SJ_UMD, :90 AS DEC_OLD_GU, \" +
    \"    :91 AS DEC_DUTY_GB, :92 AS DEC_CONT_GB, :93 AS DEC_BANIB, :94 AS DEC_KP_YN, :95 AS DEC_KRMK01, \" +
    \"    :96 AS DEC_KRMK02, :97 AS DEC_KRMK03, :98 AS DEC_KRMK04, :99 AS DEC_KRMK05, :100 AS DEC_KRMK06, \" +
    \"    :101 AS DEC_KRMK07, :102 AS DEC_KRMK08, :103 AS DEC_KRMK09, :104 AS DEC_KRMK10, :105 AS DEC_SEMAR, \" +
    \"    :106 AS DEC_BWH_CD, :107 AS DEC_DEPDAY, :108 AS DEC_LINE_C, :109 AS DEC_LINE_N, :110 AS DEC_SHIP_N, \" +
    \"    :111 AS DEC_IN_BWH, :112 AS DEC_IN_NO, :113 AS DEC_UCR_NO, :114 AS PICODE, :115 AS PISTAT, \" +
    \"    :116 AS PIDATE, :117 AS PITIME \" +
    \"FROM DUAL) S \" +
    \"ON (T.DEC_REQ_NO = S.DEC_REQ_NO) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.DEC_BUHO = S.DEC_BUHO, T.DEC_KEY1 = S.DEC_KEY1, T.DEC_KEY2 = S.DEC_KEY2, \" +
    \"        T.DEC_CHK_D = S.DEC_CHK_D, T.DEC_KEY = S.DEC_KEY, T.DEC_SENDGU = S.DEC_SENDGU, \" +
    \"        T.DEC_SR_GU = S.DEC_SR_GU, T.DEC_SCERR = S.DEC_SCERR, T.DEC_EX_COD = S.DEC_EX_COD, \" +
    \"        T.DEC_EXSANG = S.DEC_EXSANG, T.DEC_EXCUSN = S.DEC_EXCUSN, T.DEC_EX_SEQ = S.DEC_EX_SEQ, \" +
    \"        T.DEC_EX_GU = S.DEC_EX_GU, T.DEC_GO_COD = S.DEC_GO_COD, T.DEC_GO_ZIP = S.DEC_GO_ZIP, \" +
    \"        T.DEC_GOSANG = S.DEC_GOSANG, T.DEC_GONAME = S.DEC_GONAME, T.DEC_GOSANO = S.DEC_GOSANO, \" +
    \"        T.DEC_GO_SEQ = S.DEC_GO_SEQ, T.DEC_GOCUSN = S.DEC_GOCUSN, T.DEC_GOADD1 = S.DEC_GOADD1, \" +
    \"        T.DEC_GOADD2 = S.DEC_GOADD2, T.DEC_ROAD_CD = S.DEC_ROAD_CD, T.DEC_BUILD_CD = S.DEC_BUILD_CD, \" +
    \"        T.DEC_MA_COD = S.DEC_MA_COD, T.DEC_MA_ZIP = S.DEC_MA_ZIP, T.DEC_MACUSN = S.DEC_MACUSN, \" +
    \"        T.DEC_MASANG = S.DEC_MASANG, T.DEC_IND_GP = S.DEC_IND_GP, T.DEC_BYBUHO = S.DEC_BYBUHO, \" +
    \"        T.DEC_BYSANG = S.DEC_BYSANG, T.DEC_WW_C = S.DEC_WW_C, T.DEC_SIN_C1 = S.DEC_SIN_C1, \" +
    \"        T.DEC_SIN_C2 = S.DEC_SIN_C2, T.DEC_SINDAY = S.DEC_SINDAY, T.DEC_SIN_GU = S.DEC_SIN_GU, \" +
    \"        T.DEC_GRE_GU = S.DEC_GRE_GU, T.DEC_GRE_JC = S.DEC_GRE_JC, T.DEC_KJ_COD = S.DEC_KJ_COD, \" +
    \"        T.DEC_ISOCOD = S.DEC_ISOCOD, T.DEC_ISONA = S.DEC_ISONA, T.DEC_JUKJEH = S.DEC_JUKJEH, \" +
    \"        T.DEC_JH_GU = S.DEC_JH_GU, T.DEC_US_SC = S.DEC_US_SC, T.DEC_US_YC = S.DEC_US_YC, \" +
    \"        T.DEC_MADAY = S.DEC_MADAY, T.DEC_MULZIP = S.DEC_MULZIP, T.DEC_MULSN = S.DEC_MULSN, \" +
    \"        T.DEC_LC_NO = S.DEC_LC_NO, T.DEC_INV_NO = S.DEC_INV_NO, T.DEC_FILENO1 = S.DEC_FILENO1, \" +
    \"        T.DEC_FILENO2 = S.DEC_FILENO2, T.DEC_TRANSU = S.DEC_TRANSU, T.DEC_TG_N = S.DEC_TG_N, \" +
    \"        T.DEC_TG_C = S.DEC_TG_C, T.DEC_TPO_N = S.DEC_TPO_N, T.DEC_TPO_C = S.DEC_TPO_C, \" +
    \"        T.DEC_TS_KRW = S.DEC_TS_KRW, T.DEC_TS_USD = S.DEC_TS_USD, T.DEC_INDO_C = S.DEC_INDO_C, \" +
    \"        T.DEC_KJ_K_C = S.DEC_KJ_K_C, T.DEC_KJ_K_N = S.DEC_KJ_K_N, T.DEC_UNIM_C = S.DEC_UNIM_C, \" +
    \"        T.DEC_UNIM_N = S.DEC_UNIM_N, T.DEC_UNIM = S.DEC_UNIM, T.DEC_INSU_C = S.DEC_INSU_C, \" +
    \"        T.DEC_INSU_N = S.DEC_INSU_N, T.DEC_INSURE = S.DEC_INSURE, T.DEC_USNAME = S.DEC_USNAME, \" +
    \"        T.DEC_USDAY1 = S.DEC_USDAY1, T.DEC_USDAY2 = S.DEC_USDAY2, T.DEC_SND_GU = S.DEC_SND_GU, \" +
    \"        T.DEC_SNDDAY = S.DEC_SNDDAY, T.DEC_PASDAY = S.DEC_PASDAY, T.DEC_JUBSUD = S.DEC_JUBSUD, \" +
    \"        T.DEC_HWAYUL = S.DEC_HWAYUL, T.DEC_USDHAN = S.DEC_USDHAN, T.DEC_WRKDAY = S.DEC_WRKDAY, \" +
    \"        T.DEC_USERID = S.DEC_USERID, T.CRE_USER = S.CRE_USER, T.CRE_YMD = S.CRE_YMD, \" +
    \"        T.CRE_TIME = S.CRE_TIME, T.DEC_SJ_DAY = S.DEC_SJ_DAY, T.DEC_IMSI_YN = S.DEC_IMSI_YN, \" +
    \"        T.DEC_BANSONG = S.DEC_BANSONG, T.DEC_MRN_YN = S.DEC_MRN_YN, T.DEC_CAR_NO = S.DEC_CAR_NO, \" +
    \"        T.DEC_SJ_UMD = S.DEC_SJ_UMD, T.DEC_OLD_GU = S.DEC_OLD_GU, T.DEC_DUTY_GB = S.DEC_DUTY_GB, \" +
    \"        T.DEC_CONT_GB = S.DEC_CONT_GB, T.DEC_BANIB = S.DEC_BANIB, T.DEC_KP_YN = S.DEC_KP_YN, \" +
    \"        T.DEC_KRMK01 = S.DEC_KRMK01, T.DEC_KRMK02 = S.DEC_KRMK02, T.DEC_KRMK03 = S.DEC_KRMK03, \" +
    \"        T.DEC_KRMK04 = S.DEC_KRMK04, T.DEC_KRMK05 = S.DEC_KRMK05, T.DEC_KRMK06 = S.DEC_KRMK06, \" +
    \"        T.DEC_KRMK07 = S.DEC_KRMK07, T.DEC_KRMK08 = S.DEC_KRMK08, T.DEC_KRMK09 = S.DEC_KRMK09, \" +
    \"        T.DEC_KRMK10 = S.DEC_KRMK10, T.DEC_SEMAR = S.DEC_SEMAR, T.DEC_BWH_CD = S.DEC_BWH_CD, \" +
    \"        T.DEC_DEPDAY = S.DEC_DEPDAY, T.DEC_LINE_C = S.DEC_LINE_C, T.DEC_LINE_N = S.DEC_LINE_N, \" +
    \"        T.DEC_SHIP_N = S.DEC_SHIP_N, T.DEC_IN_BWH = S.DEC_IN_BWH, T.DEC_IN_NO = S.DEC_IN_NO, \" +
    \"        T.DEC_UCR_NO = S.DEC_UCR_NO, T.PICODE = S.PICODE, T.PISTAT = S.PISTAT, \" +
    \"        T.PIDATE = S.PIDATE, T.PITIME = S.PITIME \" +
    \"WHEN NOT MATCHED THEN \" +
    \"    INSERT (DEC_BUHO, DEC_KEY1, DEC_KEY2, DEC_CHK_D, DEC_KEY, DEC_SENDGU, DEC_SR_GU, DEC_SCERR, DEC_EX_COD, DEC_EXSANG, \" +
    \"            DEC_EXCUSN, DEC_EX_SEQ, DEC_EX_GU, DEC_GO_COD, DEC_GO_ZIP, DEC_GOSANG, DEC_GONAME, DEC_GOSANO, DEC_GO_SEQ, DEC_GOCUSN, \" +
    \"            DEC_GOADD1, DEC_GOADD2, DEC_ROAD_CD, DEC_BUILD_CD, DEC_MA_COD, DEC_MA_ZIP, DEC_MACUSN, DEC_MASANG, DEC_IND_GP, DEC_BYBUHO, \" +
    \"            DEC_BYSANG, DEC_WW_C, DEC_SIN_C1, DEC_SIN_C2, DEC_SINDAY, DEC_SIN_GU, DEC_GRE_GU, DEC_GRE_JC, DEC_KJ_COD, DEC_ISOCOD, \" +
    \"            DEC_ISONA, DEC_JUKJEH, DEC_JH_GU, DEC_US_SC, DEC_US_YC, DEC_MADAY, DEC_MULZIP, DEC_MULSN, DEC_LC_NO, DEC_INV_NO, \" +
    \"            DEC_FILENO1, DEC_FILENO2, DEC_TRANSU, DEC_TG_N, DEC_TG_C, DEC_TPO_N, DEC_TPO_C, DEC_TS_KRW, DEC_TS_USD, DEC_INDO_C, \" +
    \"            DEC_KJ_K_C, DEC_KJ_K_N, DEC_UNIM_C, DEC_UNIM_N, DEC_UNIM, DEC_INSU_C, DEC_INSU_N, DEC_INSURE, DEC_USNAME, DEC_USDAY1, \" +
    \"            DEC_USDAY2, DEC_SND_GU, DEC_SNDDAY, DEC_REQ_NO, DEC_PASDAY, DEC_JUBSUD, DEC_HWAYUL, DEC_USDHAN, DEC_WRKDAY, DEC_USERID, \" +
    \"            CRE_USER, CRE_YMD, CRE_TIME, DEC_SJ_DAY, DEC_IMSI_YN, DEC_BANSONG, DEC_MRN_YN, DEC_CAR_NO, DEC_SJ_UMD, DEC_OLD_GU, \" +
    \"            DEC_DUTY_GB, DEC_CONT_GB, DEC_BANIB, DEC_KP_YN, DEC_KRMK01, DEC_KRMK02, DEC_KRMK03, DEC_KRMK04, DEC_KRMK05, DEC_KRMK06, \" +
    \"            DEC_KRMK07, DEC_KRMK08, DEC_KRMK09, DEC_KRMK10, DEC_SEMAR, DEC_BWH_CD, DEC_DEPDAY, DEC_LINE_C, DEC_LINE_N, DEC_SHIP_N, \" +
    \"            DEC_IN_BWH, DEC_IN_NO, DEC_UCR_NO, PICODE, PISTAT, PIDATE, PITIME) \" +
    \"    VALUES (S.DEC_BUHO, S.DEC_KEY1, S.DEC_KEY2, S.DEC_CHK_D, S.DEC_KEY, S.DEC_SENDGU, S.DEC_SR_GU, S.DEC_SCERR, S.DEC_EX_COD, S.DEC_EXSANG, \" +
    \"            S.DEC_EXCUSN, S.DEC_EX_SEQ, S.DEC_EX_GU, S.DEC_GO_COD, S.DEC_GO_ZIP, S.DEC_GOSANG, S.DEC_GONAME, S.DEC_GOSANO, S.DEC_GO_SEQ, S.DEC_GOCUSN, \" +
    \"            S.DEC_GOADD1, S.DEC_GOADD2, S.DEC_ROAD_CD, S.DEC_BUILD_CD, S.DEC_MA_COD, S.DEC_MA_ZIP, S.DEC_MACUSN, S.DEC_MASANG, S.DEC_IND_GP, S.DEC_BYBUHO, \" +
    \"            S.DEC_BYSANG, S.DEC_WW_C, S.DEC_SIN_C1, S.DEC_SIN_C2, S.DEC_SINDAY, S.DEC_SIN_GU, S.DEC_GRE_GU, S.DEC_GRE_JC, S.DEC_KJ_COD, S.DEC_ISOCOD, \" +
    \"            S.DEC_ISONA, S.DEC_JUKJEH, S.DEC_JH_GU, S.DEC_US_SC, S.DEC_US_YC, S.DEC_MADAY, S.DEC_MULZIP, S.DEC_MULSN, S.DEC_LC_NO, S.DEC_INV_NO, \" +
    \"            S.DEC_FILENO1, S.DEC_FILENO2, S.DEC_TRANSU, S.DEC_TG_N, S.DEC_TG_C, S.DEC_TPO_N, S.DEC_TPO_C, S.DEC_TS_KRW, S.DEC_TS_USD, S.DEC_INDO_C, \" +
    \"            S.DEC_KJ_K_C, S.DEC_KJ_K_N, S.DEC_UNIM_C, S.DEC_UNIM_N, S.DEC_UNIM, S.DEC_INSU_C, S.DEC_INSU_N, S.DEC_INSURE, S.DEC_USNAME, S.DEC_USDAY1, \" +
    \"            S.DEC_USDAY2, S.DEC_SND_GU, S.DEC_SNDDAY, S.DEC_REQ_NO, S.DEC_PASDAY, S.DEC_JUBSUD, S.DEC_HWAYUL, S.DEC_USDHAN, S.DEC_WRKDAY, S.DEC_USERID, \" +
    \"            S.CRE_USER, S.CRE_YMD, S.CRE_TIME, S.DEC_SJ_DAY, S.DEC_IMSI_YN, S.DEC_BANSONG, S.DEC_MRN_YN, S.DEC_CAR_NO, S.DEC_SJ_UMD, S.DEC_OLD_GU, \" +
    \"            S.DEC_DUTY_GB, S.DEC_CONT_GB, S.DEC_BANIB, S.DEC_KP_YN, S.DEC_KRMK01, S.DEC_KRMK02, S.DEC_KRMK03, S.DEC_KRMK04, S.DEC_KRMK05, S.DEC_KRMK06, \" +
    \"            S.DEC_KRMK07, S.DEC_KRMK08, S.DEC_KRMK09, S.DEC_KRMK10, S.DEC_SEMAR, S.DEC_BWH_CD, S.DEC_DEPDAY, S.DEC_LINE_C, S.DEC_LINE_N, S.DEC_SHIP_N, \" +
    \"            S.DEC_IN_BWH, S.DEC_IN_NO, S.DEC_UCR_NO, S.PICODE, S.PISTAT, S.PIDATE, S.PITIME)\";

final string SQL_EX014_EXPMST_CONT_DEL =
    \" DELETE FROM REQ_EXPMST_CONT \" +
    \"  WHERE dec_req_no = :1 \" ;

final string SQL_EX014_EXPMST_CONT =
    \"INSERT INTO REQ_EXPMST_CONT ( \" +
    \"        DEC_KEY, DEC_SEQ, DEC_CONT_NO, DEC_REQ_NO \" +
    \"       ) \" +
    \"VALUES ( \" +
    \"        :1, :2, :3, :4 \" +
    \"       ) \";

final string SQL_EX014_EXPSUB = 
\"MERGE INTO REQ_EXPSUB T \" +
\"USING (SELECT \" +
\"    :1 AS DEC_KEY, :2 AS DEC_LINENO, :3 AS DEC_GUE_N1, :4 AS DEC_GUE_N2, :5 AS DEC_MODEL, \" +
\"    :6 AS DEC_HS_NO, :7 AS DEC_SG_C, :8 AS DEC_SG_N, :9 AS DEC_SU_C, :10 AS DEC_SU_N, \" +
\"    :11 AS DEC_S_KRW, :12 AS DEC_S_PAI, :13 AS DEC_P_COD, :14 AS DEC_WSJ_NO, :15 AS DEC_WSJ_GG, \" +
\"    :16 AS DEC_WSJ_PO, :17 AS DEC_WSJ_BG, :18 AS DEC_PO_COD, :19 AS DEC_PO_N, :20 AS DEC_KJ_GUM, \" +
\"    :21 AS DEC_ATT_YN, :22 AS DEC_REQ_NO, :23 AS PICODE, :24 AS PISTAT, :25 AS PIDATE, :26 AS PITIME \" +
\"FROM DUAL) S \" +
\"ON (T.DEC_REQ_NO = S.DEC_REQ_NO AND T.DEC_LINENO = S.DEC_LINENO) \" +
\"WHEN MATCHED THEN \" +
\"    UPDATE SET \" +
\"        T.DEC_KEY = S.DEC_KEY, T.DEC_GUE_N1 = S.DEC_GUE_N1, T.DEC_GUE_N2 = S.DEC_GUE_N2, \" +
\"        T.DEC_MODEL = S.DEC_MODEL, T.DEC_HS_NO = S.DEC_HS_NO, T.DEC_SG_C = S.DEC_SG_C, \" +
\"        T.DEC_SG_N = S.DEC_SG_N, T.DEC_SU_C = S.DEC_SU_C, T.DEC_SU_N = S.DEC_SU_N, \" +
\"        T.DEC_S_KRW = S.DEC_S_KRW, T.DEC_S_PAI = S.DEC_S_PAI, T.DEC_P_COD = S.DEC_P_COD, \" +
\"        T.DEC_WSJ_NO = S.DEC_WSJ_NO, T.DEC_WSJ_GG = S.DEC_WSJ_GG, T.DEC_WSJ_PO = S.DEC_WSJ_PO, \" +
\"        T.DEC_WSJ_BG = S.DEC_WSJ_BG, T.DEC_PO_COD = S.DEC_PO_COD, T.DEC_PO_N = S.DEC_PO_N, \" +
\"        T.DEC_KJ_GUM = S.DEC_KJ_GUM, T.DEC_ATT_YN = S.DEC_ATT_YN, \" +
\"        T.PICODE = S.PICODE, T.PISTAT = S.PISTAT, T.PIDATE = S.PIDATE, T.PITIME = S.PITIME \" +
\"WHEN NOT MATCHED THEN \" +
\"    INSERT (DEC_KEY, DEC_LINENO, DEC_GUE_N1, DEC_GUE_N2, DEC_MODEL, DEC_HS_NO, DEC_SG_C, \" +
\"            DEC_SG_N, DEC_SU_C, DEC_SU_N, DEC_S_KRW, DEC_S_PAI, DEC_P_COD, DEC_WSJ_NO, DEC_WSJ_GG, \" +
\"            DEC_WSJ_PO, DEC_WSJ_BG, DEC_PO_COD, DEC_PO_N, DEC_KJ_GUM, DEC_ATT_YN, DEC_REQ_NO, \" +
\"            PICODE, PISTAT, PIDATE, PITIME) \" +
\"    VALUES (S.DEC_KEY, S.DEC_LINENO, S.DEC_GUE_N1, S.DEC_GUE_N2, S.DEC_MODEL, S.DEC_HS_NO, S.DEC_SG_C, \" +
\"            S.DEC_SG_N, S.DEC_SU_C, S.DEC_SU_N, S.DEC_S_KRW, S.DEC_S_PAI, S.DEC_P_COD, S.DEC_WSJ_NO, S.DEC_WSJ_GG, \" +
\"            S.DEC_WSJ_PO, S.DEC_WSJ_BG, S.DEC_PO_COD, S.DEC_PO_N, S.DEC_KJ_GUM, S.DEC_ATT_YN, S.DEC_REQ_NO, \" +
\"            S.PICODE, S.PISTAT, S.PIDATE, S.PITIME)\";

final string SQL_EX014_EXPSUB_DETAIL = 
\"MERGE INTO REQ_EXPSUB_DETAIL T \" +
\"USING (SELECT \" +
\"    :1 AS DEC_KEY, :2 AS DEC_LINENO, :3 AS DEC_SEQ, :4 AS DEC_GUEKE1, :5 AS DEC_GUEKE2, \" +
\"    :6 AS DEC_GUEKE3, :7 AS DEC_GUEKE4, :8 AS DEC_GUEKE5, :9 AS DEC_GUEKE6, :10 AS DEC_GUEKE7, \" +
\"    :11 AS DEC_GUEKE8, :12 AS DEC_SBUN1, :13 AS DEC_SBUN2, :14 AS DEC_SU_N, :15 AS DEC_SU_C, \" +
\"    :16 AS DEC_DANGA, :17 AS DEC_AMOUNT, :18 AS DEC_JAECOD, :19 AS DEC_REQ_NO, :20 AS PICODE, \" +
\"    :21 AS PISTAT, :22 AS PIDATE, :23 AS PITIME \" +
\"FROM DUAL) S \" +
\"ON (T.DEC_REQ_NO = S.DEC_REQ_NO AND T.DEC_LINENO = S.DEC_LINENO AND T.DEC_SEQ = S.DEC_SEQ) \" +
\"WHEN MATCHED THEN \" +
\"    UPDATE SET \" +
\"        T.DEC_KEY = S.DEC_KEY, T.DEC_GUEKE1 = S.DEC_GUEKE1, T.DEC_GUEKE2 = S.DEC_GUEKE2, \" +
\"        T.DEC_GUEKE3 = S.DEC_GUEKE3, T.DEC_GUEKE4 = S.DEC_GUEKE4, T.DEC_GUEKE5 = S.DEC_GUEKE5, \" +
\"        T.DEC_GUEKE6 = S.DEC_GUEKE6, T.DEC_GUEKE7 = S.DEC_GUEKE7, T.DEC_GUEKE8 = S.DEC_GUEKE8, \" +
\"        T.DEC_SBUN1 = S.DEC_SBUN1, T.DEC_SBUN2 = S.DEC_SBUN2, T.DEC_SU_N = S.DEC_SU_N, \" +
\"        T.DEC_SU_C = S.DEC_SU_C, T.DEC_DANGA = S.DEC_DANGA, T.DEC_AMOUNT = S.DEC_AMOUNT, \" +
\"        T.DEC_JAECOD = S.DEC_JAECOD, T.PICODE = S.PICODE, T.PISTAT = S.PISTAT, \" +
\"        T.PIDATE = S.PIDATE, T.PITIME = S.PITIME \" +
\"WHEN NOT MATCHED THEN \" +
\"    INSERT (DEC_KEY, DEC_LINENO, DEC_SEQ, DEC_GUEKE1, DEC_GUEKE2, DEC_GUEKE3, DEC_GUEKE4, DEC_GUEKE5, \" +
\"            DEC_GUEKE6, DEC_GUEKE7, DEC_GUEKE8, DEC_SBUN1, DEC_SBUN2, DEC_SU_N, DEC_SU_C, DEC_DANGA, \" +
\"            DEC_AMOUNT, DEC_JAECOD, DEC_REQ_NO, PICODE, PISTAT, PIDATE, PITIME) \" +
\"    VALUES (S.DEC_KEY, S.DEC_LINENO, S.DEC_SEQ, S.DEC_GUEKE1, S.DEC_GUEKE2, S.DEC_GUEKE3, S.DEC_GUEKE4, S.DEC_GUEKE5, \" +
\"            S.DEC_GUEKE6, S.DEC_GUEKE7, S.DEC_GUEKE8, S.DEC_SBUN1, S.DEC_SBUN2, S.DEC_SU_N, S.DEC_SU_C, S.DEC_DANGA, \" +
\"            S.DEC_AMOUNT, S.DEC_JAECOD, S.DEC_REQ_NO, S.PICODE, S.PISTAT, S.PIDATE, S.PITIME)\";


final string SQL_EX014_EXPSUB_DTL_CHM  = 
\"MERGE INTO REQ_EXPSUB_DTL_CHM T \" +
\"USING (SELECT \" +
\"    :1 AS DEC_KEY, :2 AS DEC_LINENO, :3 AS DEC_GUE_NO, :4 AS DEC_SEQ, :5 AS DEC_MSG_CD, \" +
\"    :6 AS DEC_MSG_NA, :7 AS DEC_MSG_NO, :8 AS DEC_MSG_DA, :9 AS DEC_BUB_CD, :10 AS DEC_BUB_YN, \" +
\"    :11 AS DEC_REASON1, :12 AS DEC_REASON2, :13 AS DEC_REASON3, :14 AS DEC_PUM_CD, :15 AS DEC_REQ_NO, \" +
\"    :16 AS PICODE, :17 AS PISTAT, :18 AS PIDATE, :19 AS PITIME \" +
\"FROM DUAL) S \" +
\"ON (T.DEC_REQ_NO = S.DEC_REQ_NO AND T.DEC_SEQ = S.DEC_SEQ) \" +
\"WHEN MATCHED THEN \" +
\"    UPDATE SET \" +
\"        T.DEC_KEY = S.DEC_KEY, T.DEC_LINENO = S.DEC_LINENO, T.DEC_GUE_NO = S.DEC_GUE_NO, \" +
\"        T.DEC_MSG_CD = S.DEC_MSG_CD, T.DEC_MSG_NA = S.DEC_MSG_NA, T.DEC_MSG_NO = S.DEC_MSG_NO, \" +
\"        T.DEC_MSG_DA = S.DEC_MSG_DA, T.DEC_BUB_CD = S.DEC_BUB_CD, T.DEC_BUB_YN = S.DEC_BUB_YN, \" +
\"        T.DEC_REASON1 = S.DEC_REASON1, T.DEC_REASON2 = S.DEC_REASON2, T.DEC_REASON3 = S.DEC_REASON3, \" +
\"        T.DEC_PUM_CD = S.DEC_PUM_CD, T.PICODE = S.PICODE, T.PISTAT = S.PISTAT, \" +
\"        T.PIDATE = S.PIDATE, T.PITIME = S.PITIME \" +
\"WHEN NOT MATCHED THEN \" +
\"    INSERT (DEC_KEY, DEC_LINENO, DEC_GUE_NO, DEC_SEQ, DEC_MSG_CD, DEC_MSG_NA, DEC_MSG_NO, DEC_MSG_DA, \" +
\"            DEC_BUB_CD, DEC_BUB_YN, DEC_REASON1, DEC_REASON2, DEC_REASON3, DEC_PUM_CD, DEC_REQ_NO, \" +
\"            PICODE, PISTAT, PIDATE, PITIME) \" +
\"    VALUES (S.DEC_KEY, S.DEC_LINENO, S.DEC_GUE_NO, S.DEC_SEQ, S.DEC_MSG_CD, S.DEC_MSG_NA, S.DEC_MSG_NO, S.DEC_MSG_DA, \" +
\"            S.DEC_BUB_CD, S.DEC_BUB_YN, S.DEC_REASON1, S.DEC_REASON2, S.DEC_REASON3, S.DEC_PUM_CD, S.DEC_REQ_NO, \" +
\"            S.PICODE, S.PISTAT, S.PIDATE, S.PITIME)\";


// ============================================================================
// EX-IF015: 수출통관 신고 결과 조회 SQL
// ============================================================================
// APL_SQL_Functions.apl 에 추가

// ----------------------------------------------------------------------------
// 1. RST_EXPMST (수출신고 마스터)
// ----------------------------------------------------------------------------
final string SQL_EXIF015_RST_EXPMST = 
    \"SELECT \" +
    \"    DEC_BUHO, DEC_KEY1, DEC_KEY2, DEC_CHK_D, DEC_KEY, \" +
    \"    DEC_SENDGU, DEC_SR_GU, DEC_SCERR, DEC_EX_COD, \" +
    \"    DEC_EXSANG, DEC_EXCUSN, DEC_EX_SEQ, DEC_EX_GU, \" +
    \"    DEC_GO_COD, DEC_GO_ZIP, DEC_GOSANG, DEC_GONAME, \" +
    \"    DEC_GOSANO, DEC_GO_SEQ, DEC_GOCUSN, DEC_GOADD1, \" +
    \"    DEC_GOADD2, DEC_ROAD_CD, DEC_BUILD_CD, DEC_MA_COD, \" +
    \"    DEC_MA_ZIP, DEC_MACUSN, DEC_MASANG, DEC_IND_GP, \" +
    \"    DEC_BYBUHO, DEC_BYSANG, DEC_WW_C, DEC_SIN_C1, \" +
    \"    DEC_SIN_C2, DEC_SINDAY, DEC_SIN_GU, DEC_GRE_GU, \" +
    \"    DEC_GRE_JC, DEC_KJ_COD, DEC_ISOCOD, DEC_ISONA, \" +
    \"    DEC_JUKJEH, DEC_JH_GU, DEC_US_SC, DEC_US_YC, \" +
    \"    DEC_MADAY, DEC_MULZIP, DEC_MULSN, DEC_LC_NO, \" +
    \"    DEC_INV_NO, DEC_FILENO1, DEC_FILENO2, DEC_TRANSU, \" +
    \"    DEC_TG_N, DEC_TG_C, DEC_TPO_N, DEC_TPO_C, \" +
    \"    DEC_TS_KRW, DEC_TS_USD, DEC_INDO_C, DEC_KJ_K_C, \" +
    \"    DEC_KJ_K_N, DEC_UNIM_C, DEC_UNIM_N, DEC_UNIM, \" +
    \"    DEC_INSU_C, DEC_INSU_N, DEC_INSURE, DEC_USNAME, \" +
    \"    DEC_USDAY1, DEC_USDAY2, DEC_SND_GU, DEC_SNDDAY, \" +
    \"    DEC_REQ_NO, DEC_PASDAY, DEC_JUBSUD, DEC_HWAYUL, \" +
    \"    DEC_USDHAN, DEC_WRKDAY, DEC_USERID, CRE_USER, \" +
    \"    CRE_YMD, CRE_TIME, DEC_SJ_DAY, DEC_IMSI_YN, \" +
    \"    DEC_BANSONG, DEC_MRN_YN, DEC_CAR_NO, DEC_SJ_UMD, \" +
    \"    DEC_OLD_GU, DEC_DUTY_GB, DEC_CONT_GB, DEC_BANIB, \" +
    \"    DEC_KP_YN, DEC_KRMK01, DEC_KRMK02, DEC_KRMK03, \" +
    \"    DEC_KRMK04, DEC_KRMK05, DEC_KRMK06, DEC_KRMK07, \" +
    \"    DEC_KRMK08, DEC_KRMK09, DEC_KRMK10, DEC_SEMAR, \" +
    \"    DEC_BWH_CD, DEC_DEPDAY, DEC_LINE_C, DEC_LINE_N, \" +
    \"    DEC_SHIP_N, DEC_IN_BWH, DEC_IN_NO, DEC_UCR_NO \" +
    \"FROM RST_EXPMST \" +
    \"WHERE DEC_REQ_NO = :1 \";

// ----------------------------------------------------------------------------
// 2. RST_EXPMST_CONT (컨테이너 정보)
// ----------------------------------------------------------------------------
final string SQL_EXIF015_RST_EXPMST_CONT = 
    \"SELECT \" +
    \"    DEC_KEY, DEC_SEQ, DEC_CONT_NO, DEC_REQ_NO \" +
    \"FROM RST_EXPMST_CONT \" +
    \"WHERE DEC_REQ_NO = :1 \" +
    \"ORDER BY DEC_SEQ \";

// ----------------------------------------------------------------------------
// 3. RST_EXPSUB (품목 정보)
// ----------------------------------------------------------------------------
final string SQL_EXIF015_RST_EXPSUB = 
    \"SELECT \" +
    \"    DEC_KEY, DEC_LINENO, DEC_GUE_N1, DEC_GUE_N2, \" +
    \"    DEC_MODEL, DEC_HS_NO, DEC_SG_C, DEC_SG_N, \" +
    \"    DEC_SU_C, DEC_SU_N, DEC_S_KRW, DEC_S_PAI, \" +
    \"    DEC_P_COD, DEC_WSJ_NO, DEC_WSJ_GG, DEC_WSJ_PO, \" +
    \"    DEC_WSJ_BG, DEC_PO_COD, DEC_PO_N, DEC_KJ_GUM, \" +
    \"    DEC_ATT_YN, DEC_REQ_NO \" +
    \"FROM RST_EXPSUB \" +
    \"WHERE DEC_REQ_NO = :1 \" +
    \"ORDER BY DEC_LINENO \";

// ----------------------------------------------------------------------------
// 4. RST_EXPSUB_DETAIL (품목 상세)
// ----------------------------------------------------------------------------
final string SQL_EXIF015_RST_EXPSUB_DETAIL = 
    \"SELECT \" +
    \"    DEC_KEY, DEC_LINENO, DEC_SEQ, DEC_GUEKE1, \" +
    \"    DEC_GUEKE2, DEC_GUEKE3, DEC_GUEKE4, DEC_GUEKE5, \" +
    \"    DEC_GUEKE6, DEC_GUEKE7, DEC_GUEKE8, DEC_SBUN1, \" +
    \"    DEC_SBUN2, DEC_SU_N, DEC_SU_C, DEC_DANGA, \" +
    \"    DEC_AMOUNT, DEC_JAECOD, DEC_REQ_NO \" +
    \"FROM RST_EXPSUB_DETAIL \" +
    \"WHERE DEC_REQ_NO = :1 \" +
    \"ORDER BY DEC_LINENO, DEC_SEQ \";

// ----------------------------------------------------------------------------
// 5. RST_EXPSUB_DTL_CHM (첨부서류)
// ----------------------------------------------------------------------------
final string SQL_EXIF015_RST_EXPSUB_DTL_CHM = 
    \"SELECT \" +
    \"    DEC_KEY, DEC_LINENO, DEC_GUE_NO, DEC_SEQ, \" +
    \"    DEC_MSG_CD, DEC_MSG_NA, DEC_MSG_NO, DEC_MSG_DA, \" +
    \"    DEC_BUB_CD, DEC_BUB_YN, DEC_REASON1, DEC_REASON2, \" +
    \"    DEC_REASON3, DEC_PUM_CD, DEC_REQ_NO \" +
    \"FROM RST_EXPSUB_DTL_CHM \" +
    \"WHERE DEC_REQ_NO = :1 \" +
    \"ORDER BY DEC_LINENO, DEC_GUE_NO, DEC_SEQ \";

",
    "$Type": "dr.APLProfileData",
    "$Version": 1.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a.zip"
}