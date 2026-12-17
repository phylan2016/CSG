{
  "Key": "DR1753401764304",
  "Name": "APL_SQL_Functions",
  "Type": "APL Code",
  "Version": 23,
  "Folder": "ModuleSD_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "Definition": "
/* MERCURY : SQL-SERVER */
// Invoice Header 수신 
// inValues는 실제 인입되는 Data를 in value 형식에 맞게 변환
// ex) 인입데이터 : 'JJ' + '2500272805' + '500', 'JJ' + '2500350280'+'500'
//     변환데이터 : 'JJ'2500272805500','JJ2500350280500'
final string SQL_SD10220 =  
    \"SELECT A.FACTORYCODE, A.INVOICENO, A.PONUMBER, A.CARTONS, A.LC, \" +
    \"       CONVERT(VARCHAR(8), A.SHIPDATE,112) AS SHIPDATE, \" +
    \"       CONVERT(VARCHAR(8), A.SHIPDATE,112) AS INVOICEDATE \" +
    \"  FROM RPTCIHEADER A \" +
    \" WHERE 1 = ? \" +
    \"   AND (A.FACTORYCODE + A.INVOICENO + A.PONUMBER) IN ( inValues ) \" +
    \"   AND A.REPORTREQUEST = ( SELECT MAX(B.REPORTREQUEST) \" +
    \"                             FROM RPTCIHEADER B \" +
    \"                            WHERE B.FACTORYCODE = A.FACTORYCODE \" +
    \"                              AND B.INVOICENO   = A.INVOICENO \" +
    \"                              AND B.PONUMBER    = A.PONUMBER \" +
    \"                            GROUP BY B.INVOICENO ) \";

// Invoice Item 수신
// inValues는 실제 인입되는 Data를 in value 형식에 맞게 변환
// ex) 인입데이터 : 'JJ' + '2500272805' + '500' + '10', 'JJ' + '2500350280'+'500' + '20'
//     변환데이터 : 'JJ'250027280550010','JJ250035028050020'
final string SQL_SD10230 = 
    \"SELECT A.FACTORYCODE, A.INVOICENO, A.PONUMBER, A.ITEMSEQ, A.TOTALQTY, A.PRICE \" +
    \"  FROM RPTCILINE A \" +
    \" WHERE 1 = ? \" +
    \"   AND (A.FACTORYCODE + A.INVOICENO + A.PONUMBER + CONVERT(VARCHAR, A.ITEMSEQ, 120) ) IN ( inValues ) \" +
    \"   AND A.REPORTREQUEST = ( SELECT MAX(B.REPORTREQUEST) \" +
    \"                             FROM RPTCILINE B \" +
    \"                            WHERE B.FACTORYCODE = A.FACTORYCODE \" +
    \"                              AND B.INVOICENO   = A.INVOICENO \" +
    \"                              AND B.PONUMBER    = A.PONUMBER \" +
    \"                              AND B.ITEMSEQ     = A.ITEMSEQ \" +
    \"                           GROUP BY B.INVOICENO ) \";

// Invoice Recv 수신(SD-IF011 SD-I-020 Invoice 정보 (ODATA 로 API 연결))
// inValues는 실제 인입되는 Data를 in value 형식에 맞게 변환
// ex) 인입데이터 : 'JJ' + '2500272805' + '500', 'JJ' + '2500350280'+'500'
//     변환데이터 : 'JJ'2500272805500','JJ2500350280500'
final string SQL_SD10270 = 
    \"SELECT CT.LIFNR AS FACTORYCODE, LP.PRONU AS INVOICENO, LS.VGBEL AS PONUMBER, LS.VGPOS AS ITEMSEQ, CT.CARTON AS CARTONS, \" +
    \"       CONVERT(VARCHAR, LP.PRODA, 112) AS SHIPDATE, CONVERT(VARCHAR, LP.PRODA, 112) AS INVOICEDATE, CT.TOTALQTY AS TOTALQTY, LS.NTGEW AS NTGEW, LS.BRGEW AS BRGEW, \" +
    \"       LS.VOLUM AS VOLUM, ET.KEBTR AS FOB, ET.J_3ANETP AS TRACY, EP.WAERS    AS WAERS, EP.MEINS AS MEINS \" +
    \"  FROM ( SELECT A1.LIFNR, A1.TKNUM, A1.EBELN, A1.EBELP, MAX(A1.ETENR) AS ETENR, \" +
    \"                A1.VBELN, A1.POSNR, COUNT(*) AS CARTON, SUM(A1.FFS_CRTN_QTY) AS TOTALQTY \" +
    \"           FROM VEPO A1 WITH (NOLOCK) \" +
    \"          WHERE A1.TKNUM IN ( SELECT MAX(A2.TKNUM) AS TKNUM \" +
    \"                                FROM VEPO A2 WITH (NOLOCK) \" +
    \"                               WHERE 1 = ? \" +
    \"                                 AND (A2.LIFNR + A2.EBELN + CONVERT(VARCHAR, A2.EBELP, 120) ) IN ( inValues ) \" +
    \"                                 AND A2.TKNUM IS NOT NULL \" +
    \"                              GROUP BY A2.LIFNR, A2.EBELN, A2.EBELP ) \" +
    \"         GROUP BY A1.LIFNR, A1.TKNUM, A1.EBELN, A1.EBELP, A1.VBELN, A1.POSNR ) AS CT \" +
    \"       LEFT JOIN LIPS AS LS WITH (NOLOCK) \" +
    \"    ON CT.VBELN = LS.VBELN \" +
    \"   AND CT.TKNUM = LS.TKNUM \" +
    \"   AND CT.LIFNR = LS.LIFNR \" +
    \"   AND CT.POSNR = LS.POSNR \" +
    \"       LEFT JOIN LIKP AS LP WITH (NOLOCK) \" +
    \"    ON LS.LIFNR = LP.LIFNR \" +
    \"   AND LS.TKNUM = LP.TKNUM \" +
    \"   AND LS.VBELN = LP.VBELN \" +
    \"       LEFT JOIN EKET) AS ET WITH (NOLOCK \" +
    \"    ON CT.EBELN = ET.EBELN \" +
    \"   AND CT.EBELP = ET.EBELP \" +
    \"   AND CT.ETENR = ET.ETENR \" +
    \"       LEFT JOIN EKPO AS EP WITH (NOLOCK) \" +
    \"    ON CT.EBELN = EP.EBELN \" +
    \"   AND CT.EBELP = EP.EBELP \";

// Packing 정보 수신(SD-IF010 SD-I-110 Packing 정보 (UCC - NPO  정보 분석))
// 2025.09.23 where 조건 변경
final string SQL_EX10021 =  
    \"SELECT (CASE WHEN I.PO_REF = ' ' THEN B.EBELN ELSE I.PO_REF END) AS EBELN, B.EBELP, B.ETENR, D.J_3ASIZE, B.FFS_CRTN_QTY, \" +
    \"       A.VENUM, A.FFS_CRTN_TYP, A.EXIDV, RIGHT('0' + D.EAN11, 12) AS UPC_NU, G.FFS_LENGTH_OUTER, \" +
    \"       G.FFS_WIDTH_OUTER, G.FFS_HEIGHT_OUTER, G.FFS_CRTN_VOLUME, G.FFS_CRTN_WEIGHT, G.FFS_CRTN_DESC_METRIC, \" +
    \"       G.FFS_WEIGHT_UNIT, G.FFS_MEASUREMENT_UNIT, G.FFS_CRTN_VOLUME_UNIT, G.FFS_CRTN_USE_TYPE, E.TKNUM, \" +
    \"       E.PRONU, A.BRGEW, A.NTGEW, F.BRGEW AS TOT_BRGEW, F.NTGEW AS TOT_NTGEW, \" +
    \"       F.VOLUM AS TOT_VOLUM, H.MATNR, H.NETPR, H.WAERS, H.FFS_STENCIL_SHIPTO, \" +
    \"       H.FFS_STENCIL_DEST, H.FFS_STENCIL_ORIGIN, B.LIFNR WERKS, M.GENDERAGE, M.GENDERAGENAME \" +
    \"  FROM VEKP A  WITH (NOLOCK) \" +
    \"       LEFT JOIN VEPO B WITH (NOLOCK) ON A.LIFNR = B.LIFNR \" +
    \"                       AND A.VENUM = B.VENUM \" +
    \"       LEFT JOIN EKET D WITH (NOLOCK) ON B.EBELN = D.EBELN \" +
    \"                       AND B.EBELP = D.EBELP \" +
    \"                       AND B.ETENR = D.ETENR \" +
    \"       LEFT JOIN LIKP E WITH (NOLOCK) ON B.LIFNR = E.LIFNR \" +
    \"                       AND B.TKNUM = E.TKNUM \" +
    \"                       AND B.VBELN = E.VBELN \" +
    \"       LEFT JOIN LIPS F WITH (NOLOCK) ON B.LIFNR = F.LIFNR \" +
    \"                       AND B.TKNUM = F.TKNUM \" +
    \"                       AND B.VBELN = F.VBELN \" +
    \"                       AND B.POSNR = F.POSNR \" +
    \"       LEFT JOIN EKPO H WITH (NOLOCK) ON B.EBELN = H.EBELN \" +
    \"                       AND B.EBELP = H.EBELP \" +
    \"       LEFT JOIN EKKO I WITH (NOLOCK) ON B.EBELN = I.EBELN \" +
    \"       LEFT JOIN FFSCRTN G WITH (NOLOCK) ON A.FFS_CRTN_TYP = G.FFS_CRTN_TYP \" +
    \"       LEFT JOIN MARA M WITH (NOLOCK) ON H.MATNR = M.MATNR \" + 
    \" WHERE B.LIFNR = 'VJ' \"+ 
    \"   AND A.FFS_CHNG_DTTM BETWEEN  CONVERT(DATETIME, ?, 120) AND  CONVERT(DATETIME, ?, 120) \" +
    \" ORDER BY B.EBELN, B.EBELP, B.ETENR, B.VENUM \";
//     \" WHERE B.LIFNR = ? \" +
//     \"   AND B.EBELN = ? \" +
//     \"   AND B.EBELP = ? \" +
//     \" ORDER BY B.EBELN, B.EBELP, B.ETENR, B.VENUM \";

// Packing 정보 수신(SD-IF010 SD-I-110 Packing 정보 (UCC - NPO  정보 분석))
// 2025.09.23 where 조건 변경
final string SQL_SD_I_110 =  
 \"SELECT (CASE WHEN I.PO_REF = ' ' THEN B.EBELN ELSE I.PO_REF END) AS EBELN, \" +
    \"       B.EBELP, B.ETENR, D.J_3ASIZE, B.FFS_CRTN_QTY, \" +
    \"       A.VENUM, A.FFS_CRTN_TYP, A.EXIDV, RIGHT('0' + D.EAN11, 12) AS UPC_NU, \" +
    \"       G.FFS_LENGTH_OUTER, G.FFS_WIDTH_OUTER, G.FFS_HEIGHT_OUTER, \" +
    \"       G.FFS_CRTN_VOLUME, G.FFS_CRTN_WEIGHT, \" +
    \"       (ML.FFS_GROSS_WGHT - ML.FFS_NET_WGHT) AS BOX_WGT, \" +
    \"       G.FFS_CRTN_DESC_METRIC, G.FFS_WEIGHT_UNIT, G.FFS_MEASUREMENT_UNIT, \" +
    \"       G.FFS_CRTN_VOLUME_UNIT, G.FFS_CRTN_USE_TYPE, \" +
    \"       E.TKNUM, E.PRONU, A.BRGEW, A.NTGEW, \" +
    \"       F.BRGEW AS TOT_BRGEW, F.NTGEW AS TOT_NTGEW, F.VOLUM AS TOT_VOLUM, \" +
    \"       H.MATNR, H.NETPR, H.WAERS, \" +
    \"       H.FFS_STENCIL_SHIPTO, H.FFS_STENCIL_DEST, H.FFS_STENCIL_ORIGIN, \" +
    \"       B.LIFNR AS WERKS, M.GENDERAGE, M.GENDERAGENAME, \" +
    \"       CONVERT(VARCHAR(8), A.FFS_ADD_DTTM, 112) + REPLACE(CONVERT(VARCHAR(8), A.FFS_ADD_DTTM, 108), ':', '') AS FFS_ADD_DTTM, \" +
    \"       CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 112) + REPLACE(CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 108), ':', '') AS FFS_CHNG_DTTM \" +
    \"  FROM VEKP A WITH (NOLOCK) \" +
    \"       INNER JOIN VEPO B WITH (NOLOCK) ON A.LIFNR = B.LIFNR \" +
    \"                       AND A.VENUM = B.VENUM \" +
    \"       LEFT JOIN EKET D WITH (NOLOCK) ON B.EBELN = D.EBELN \" +
    \"                       AND B.EBELP = D.EBELP \" +
    \"                       AND B.ETENR = D.ETENR \" +
    \"       LEFT JOIN LIKP E WITH (NOLOCK) ON B.LIFNR = E.LIFNR \" +
    \"                       AND B.TKNUM = E.TKNUM \" +
    \"                       AND B.VBELN = E.VBELN \" +
    \"       LEFT JOIN LIPS F WITH (NOLOCK) ON B.LIFNR = F.LIFNR \" +
    \"                       AND B.TKNUM = F.TKNUM \" +
    \"                       AND B.VBELN = F.VBELN \" +
    \"                       AND B.POSNR = F.POSNR \" +
    \"       LEFT JOIN EKPO H WITH (NOLOCK) ON B.EBELN = H.EBELN \" +
    \"                       AND B.EBELP = H.EBELP \" +
    \"       LEFT JOIN EKKO I WITH (NOLOCK)ON B.EBELN = I.EBELN \" +
    \"       LEFT JOIN MARASZLFA1 ML WITH (NOLOCK) ON H.MATNR = ML.MATNR \" +
    \"                               AND D.J_3ASIZE = ML.SIZEDESCRIPTION \" +
    \"       LEFT JOIN FFSCRTN G WITH (NOLOCK) ON A.FFS_CRTN_TYP = G.FFS_CRTN_TYP \" +
    \"       LEFT JOIN MARA M WITH (NOLOCK) ON H.MATNR = M.MATNR \" + 
    \" WHERE B.LIFNR = ? \"+ 
    \"   AND A.FFS_CHNG_DTTM >= ? \" +
    \"   AND A.FFS_CHNG_DTTM <= ? \" ;
//    \" ORDER BY B.EBELN, B.EBELP, B.ETENR, B.VENUM \";
//     \" WHERE B.LIFNR = ? \" +
//     \"   AND B.EBELN = ? \" +
//     \"   AND B.EBELP = ? \" +
//     \" ORDER BY B.EBELN, B.EBELP, B.ETENR, B.VENUM \";


final string SQL_SD_I_111_DATE=  
 \"SELECT (CASE WHEN I.PO_REF = ' ' THEN B.EBELN ELSE I.PO_REF END) AS EBELN, \" +
    \"       B.EBELP, B.ETENR, D.J_3ASIZE, B.FFS_CRTN_QTY, \" +
    \"       A.VENUM, A.FFS_CRTN_TYP, A.EXIDV, RIGHT('0' + D.EAN11, 12) AS UPC_NU, \" +
    \"       G.FFS_LENGTH_OUTER, G.FFS_WIDTH_OUTER, G.FFS_HEIGHT_OUTER, \" +
    \"       G.FFS_CRTN_VOLUME, G.FFS_CRTN_WEIGHT, \" +
    \"       (ML.FFS_GROSS_WGHT - ML.FFS_NET_WGHT) AS BOX_WGT, \" +
    \"       G.FFS_CRTN_DESC_METRIC, G.FFS_WEIGHT_UNIT, G.FFS_MEASUREMENT_UNIT, \" +
    \"       G.FFS_CRTN_VOLUME_UNIT, G.FFS_CRTN_USE_TYPE, \" +
    \"       E.TKNUM, E.PRONU, A.BRGEW, A.NTGEW, \" +
    \"       F.BRGEW AS TOT_BRGEW, F.NTGEW AS TOT_NTGEW, F.VOLUM AS TOT_VOLUM, \" +
    \"       H.MATNR, H.NETPR, H.WAERS, \" +
    \"       H.FFS_STENCIL_SHIPTO, H.FFS_STENCIL_DEST, H.FFS_STENCIL_ORIGIN, \" +
    \"       B.LIFNR AS WERKS, M.GENDERAGE, M.GENDERAGENAME, \" +
    \"       CONVERT(VARCHAR(8), A.FFS_ADD_DTTM, 112) + REPLACE(CONVERT(VARCHAR(8), A.FFS_ADD_DTTM, 108), ':', '') AS FFS_ADD_DTTM, \" +
    \"       CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 112) + REPLACE(CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 108), ':', '') AS FFS_CHNG_DTTM \" +
    \"  FROM VEKP A  WITH (NOLOCK) \" +
    \"       INNER JOIN VEPO B WITH (NOLOCK) ON A.LIFNR = B.LIFNR \" +
    \"                       AND A.VENUM = B.VENUM \" +
    \"       LEFT JOIN EKET D WITH (NOLOCK) ON B.EBELN = D.EBELN \" +
    \"                       AND B.EBELP = D.EBELP \" +
    \"                       AND B.ETENR = D.ETENR \" +
    \"       LEFT JOIN LIKP E WITH (NOLOCK) ON B.LIFNR = E.LIFNR \" +
    \"                       AND B.TKNUM = E.TKNUM \" +
    \"                       AND B.VBELN = E.VBELN \" +
    \"       LEFT JOIN LIPS F WITH (NOLOCK) ON B.LIFNR = F.LIFNR \" +
    \"                       AND B.TKNUM = F.TKNUM \" +
    \"                       AND B.VBELN = F.VBELN \" +
    \"                       AND B.POSNR = F.POSNR \" +
    \"       LEFT JOIN EKPO H WITH (NOLOCK) ON B.EBELN = H.EBELN \" +
    \"                       AND B.EBELP = H.EBELP \" +
    \"       LEFT JOIN EKKO I WITH (NOLOCK) ON B.EBELN = I.EBELN \" +
    \"       LEFT JOIN MARASZLFA1 ML WITH (NOLOCK) ON H.MATNR = ML.MATNR \" +
    \"                               AND D.J_3ASIZE = ML.SIZEDESCRIPTION \" +
    \"       LEFT JOIN FFSCRTN G WITH (NOLOCK) ON A.FFS_CRTN_TYP = G.FFS_CRTN_TYP \" +
    \"       LEFT JOIN MARA M WITH (NOLOCK) ON H.MATNR = M.MATNR \" + 
    \" WHERE B.LIFNR = ? \" +
    \"   AND A.FFS_CHNG_DTTM >= ? \" +
    \"   AND A.FFS_CHNG_DTTM <= ? \" ;
//    \" ORDER BY B.EBELN, B.EBELP, B.ETENR, B.VENUM \";

final string SQL_SD_I_111_EBELN =   
 \"SELECT (CASE WHEN I.PO_REF = ' ' THEN B.EBELN ELSE I.PO_REF END) AS EBELN, \" +
    \"       B.EBELP, B.ETENR, D.J_3ASIZE, B.FFS_CRTN_QTY, \" +
    \"       A.VENUM, A.FFS_CRTN_TYP, A.EXIDV, RIGHT('0' + D.EAN11, 12) AS UPC_NU, \" +
    \"       G.FFS_LENGTH_OUTER, G.FFS_WIDTH_OUTER, G.FFS_HEIGHT_OUTER, \" +
    \"       G.FFS_CRTN_VOLUME, G.FFS_CRTN_WEIGHT, \" +
    \"       (ML.FFS_GROSS_WGHT - ML.FFS_NET_WGHT) AS BOX_WGT, \" +
    \"       G.FFS_CRTN_DESC_METRIC, G.FFS_WEIGHT_UNIT, G.FFS_MEASUREMENT_UNIT, \" +
    \"       G.FFS_CRTN_VOLUME_UNIT, G.FFS_CRTN_USE_TYPE, \" +
    \"       E.TKNUM, E.PRONU, A.BRGEW, A.NTGEW, \" +
    \"       F.BRGEW AS TOT_BRGEW, F.NTGEW AS TOT_NTGEW, F.VOLUM AS TOT_VOLUM, \" +
    \"       H.MATNR, H.NETPR, H.WAERS, \" +
    \"       H.FFS_STENCIL_SHIPTO, H.FFS_STENCIL_DEST, H.FFS_STENCIL_ORIGIN, \" +
    \"       B.LIFNR AS WERKS, M.GENDERAGE, M.GENDERAGENAME, \" +
    \"       CONVERT(VARCHAR(8), A.FFS_ADD_DTTM, 112) + REPLACE(CONVERT(VARCHAR(8), A.FFS_ADD_DTTM, 108), ':', '') AS FFS_ADD_DTTM, \" +
    \"       CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 112) + REPLACE(CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 108), ':', '') AS FFS_CHNG_DTTM \" +
    \"  FROM VEKP A  WITH (NOLOCK) \" +
    \"       INNER JOIN VEPO B WITH (NOLOCK) ON A.LIFNR = B.LIFNR \" +
    \"                       AND A.VENUM = B.VENUM \" +
    \"       LEFT JOIN EKET D WITH (NOLOCK) ON B.EBELN = D.EBELN \" +
    \"                       AND B.EBELP = D.EBELP \" +
    \"                       AND B.ETENR = D.ETENR \" +
    \"       LEFT JOIN LIKP E WITH (NOLOCK) ON B.LIFNR = E.LIFNR \" +
    \"                       AND B.TKNUM = E.TKNUM \" +
    \"                       AND B.VBELN = E.VBELN \" +
    \"       LEFT JOIN LIPS F WITH (NOLOCK) ON B.LIFNR = F.LIFNR \" +
    \"                       AND B.TKNUM = F.TKNUM \" +
    \"                       AND B.VBELN = F.VBELN \" +
    \"                       AND B.POSNR = F.POSNR \" +
    \"       LEFT JOIN EKPO H WITH (NOLOCK) ON B.EBELN = H.EBELN \" +
    \"                       AND B.EBELP = H.EBELP \" +
    \"       LEFT JOIN EKKO I WITH (NOLOCK) ON B.EBELN = I.EBELN \" +
    \"       LEFT JOIN MARASZLFA1 ML WITH (NOLOCK) ON H.MATNR = ML.MATNR \" +
    \"                               AND D.J_3ASIZE = ML.SIZEDESCRIPTION \" +
    \"       LEFT JOIN FFSCRTN G WITH (NOLOCK) ON A.FFS_CRTN_TYP = G.FFS_CRTN_TYP \" +
    \"       LEFT JOIN MARA M WITH (NOLOCK) ON H.MATNR = M.MATNR \" + 
    \" WHERE B.LIFNR = ? \" +
    \"   AND (  (I.PO_REF IN ('', ' ') AND B.EBELN = ?) \" + 
    \"       OR (I.PO_REF NOT IN ('', ' ') AND I.PO_REF = ?)) \" +
    \"   AND B.EBELP like ? \" ;
//    \" ORDER BY B.EBELN, B.EBELP, B.ETENR, B.VENUM \";


// NYB 오더 출고 실적 수신
// ID_Order_GI_Scan(SD-IF014 SD-I-150_NBY_getFG_GI 출고된 NBY 오더 수신 I/F)
// Response Json 속성 중 매칭되는 Table 컬럼이 없는 경우 ''로 임시 생성 함.
final string SQL_SD_I_150 = 
    \"SELECT PH.FAC_CODE, PH.SHP_GRP, PT.WORK_ORDER, PH.ORD_ID, PH.REC_DATE, \" +
    \"       PT.ETS_DATE, PT.RSD_DATE, PH.CGAC, PH.PLAN_DATE, NVL(PH.COMPLETE_DATE, ''), \" +
    \"       PH.SCAN_DATE, PH.DEST_CODE,  C.RE_COUNTRY, PH.STYLE_CD, PH.GEN, \" +
    \"       PH.ORGSIZE, PH.PO_CODE, PH.QTY, IT.PACK_QTY, NVL(IT.DS_FOB, ''), \" +
    \"       NVL(IT.VJ_FOB, '') AS FAC_FOB, NVL(IH.PAY_TRM, ''), NVL(IH.INV_DATE, ''), NVL(IH.INV_NO, ''),  \" +
    \"       NVL(IH.CON_NO, ''), IT.G_WEIGHT, IT.N_WEIGHT, IT.CBM_VOL \" +
    \"  FROM MSID_SALE_HEAD PH, \" +
    \"       MSID_SALE_DETAIL PT, \" +
    \"       MSID_SALE_CSV C, \" +
    \"       MSID_SALE_INV_TAIL IT, \" +
    \"       MSID_SALE_INV_HEAD IH \" +
    \" WHERE PH.SHP_GRP = PT.SHP_GRP \" +
    \"   AND PH.SHP_GRP = C.REFERENCE2(+) \" +
    \"   AND PH.SHP_GRP = IT.SHP_GRP(+) \" +
    \"   AND IT.INV_NO = IH.INV_NO(+) \" +
    \"   AND PH.FAC_CODE = ? \" +
    \"   AND PH.SCAN_DATE = ? \" +
    \"GROUP BY PH.SHP_GRP, PH.FAC_CODE, PH.REC_DATE, PH.PO_CODE, \" +
    \"         PH.ORD_ID, PH.CGAC, PH.DEST_CODE, PH.STYLE_CD, \" +
    \"         PH.GEN, PH.ORGSIZE, PH.QTY, PH.PLAN_DATE, \" +
    \"         PH.SCAN_DATE, PH.COMPLETE_DATE, PT.WORK_ORDER, PT.RSD_DATE, \" +
    \"         PT.ETS_DATE, \" +
    \"         IT.G_WEIGHT, IT.N_WEIGHT, IT.CBM_VOL, C.RE_COUNTRY, \" +
    \"         IT.DS_FOB, IT.VJ_FOB, \" +
    \"         IH.INV_NO, IH.INV_DATE, IH.PAY_TRM, IH.CON_NO, \" +
    \"         IT.PACK_QTY \" +
    \"ORDER BY IH.INV_DATE, PH.CGAC, PH.SHP_GRP \";



// SD-I-151_LMES PULL NBY GR_GI
// 출고
final string SQL_SD_I_151 =  
    \"SELECT \" + 
    \"   NVL(PH.FAC_CODE, '') AS FAC_CODE \" + 
    \" , NVL(PH.SHP_GRP, '') AS SHP_GRP \" + 
    \" , NVL(PT.WORK_ORDER, '') AS WORK_ORDER \" + 
    \" , NVL(PH.ORD_ID, '') AS ORD_ID \" + 
    \" , NVL(PH.REC_DATE, '') AS REC_DATE \" +
    \" , NVL(PT.ETS_DATE, '') AS ETS_DATE \" + 
    \" , NVL(PT.RSD_DATE, '') AS RSD_DATE \" + 
    \" , NVL(PH.CGAC, '') AS CGAC \" + 
    \" , NVL(PH.PLAN_DATE, '') AS PLAN_DATE \" + 
    \" , NVL(PH.COMPLETE_DATE, '') AS COMPLETE_DATE \" +
    \" , NVL(PH.SCAN_DATE, '') AS SCAN_DATE \" + 
    \" , NVL(PH.DEST_CODE, '') AS DEST_CODE \" +
    \" , NVL(C.RE_COUNTRY, '') AS RE_COUNTRY \" +
    \" , NVL(PH.STYLE_CD, '') AS STYLE_CD \" + 
    \" , NVL(PH.GEN, '') AS GEN \" +
    \" , NVL(PH.ORGSIZE, '') AS ORGSIZE \" + 
    \" , NVL(PH.PO_CODE, '') AS PO_CODE \" + 
    \" , PH.QTY \" +
    \" , NVL(IT.PACK_QTY, 0) AS PACK_QTY \" + 
    \" , NVL(IT.DS_FOB, '0') AS DS_FOB \" +
    \" , NVL(IT.VJ_FOB, '0') AS FAC_FOB \" + 
    \" , NVL(IH.PAY_TRM, '') AS PAY_TRM \" + 
    \" , NVL(IH.INV_DATE, '') AS INV_DATE \" + 
    \" , IH.INV_NO \" +
    \" , NVL(IH.CON_NO, '') AS CON_NO \" +
    \" , NVL(IT.G_WEIGHT, 0) AS G_WEIGHT \" +
    \" , NVL(IT.N_WEIGHT, 0) AS N_WEIGHT \" +
    \" , NVL(IT.CBM_VOL , 0) AS CBM_VOL  \" +
    \"  FROM MSID_SALE_HEAD PH, \" +
    \"       MSID_SALE_DETAIL PT, \" +
    \"       MSID_SALE_CSV C, \" +
    \"       MSID_SALE_INV_TAIL IT, \" +
    \"       MSID_SALE_INV_HEAD IH \" +
    \" WHERE PH.SHP_GRP = PT.SHP_GRP \" +
    \"   AND PH.SHP_GRP = C.REFERENCE2(+) \" +
    \"   AND PH.SHP_GRP = IT.SHP_GRP(+) \" +
    \"   AND IT.INV_NO = IH.INV_NO(+) \" +
    \"   AND PH.FAC_CODE = ? \" +
    \"   AND PH.SCAN_DATE = ? \" +
    \"GROUP BY PH.SHP_GRP, PH.FAC_CODE, PH.REC_DATE, PH.PO_CODE, \" +
    \"         PH.ORD_ID, PH.CGAC, PH.DEST_CODE, PH.STYLE_CD, \" +
    \"         PH.GEN, PH.ORGSIZE, PH.QTY, PH.PLAN_DATE, \" +
    \"         PH.SCAN_DATE, PH.COMPLETE_DATE, PT.WORK_ORDER, PT.RSD_DATE, \" +
    \"         PT.ETS_DATE, \" +
    \"         NVL(IT.G_WEIGHT, 0), NVL(IT.N_WEIGHT, 0), NVL(IT.CBM_VOL , 0), \" +
    \"         C.RE_COUNTRY, IT.DS_FOB, IT.VJ_FOB, \" +
    \"         IH.INV_NO, IH.INV_DATE, IH.PAY_TRM, IH.CON_NO, \" +
    \"         IT.PACK_QTY \" +
    \"ORDER BY IH.INV_DATE, PH.CGAC, PH.SHP_GRP \";

    
    
// ID_Order_Production_GR(SD-IF015 SD-I-160_NBY_get_Production_GR 생산입고 NBY 오더 수신 I/F)
final string SQL_SD_I_160 = 
\"SELECT SHP_GRP AS Shipgroupid, WORK_ORDER AS Workorderid, TO_NUMBER(QTY) AS Total, UPD_YN AS UpdFlag, SCAN_DATE AS Erdat, SCAN_HOUR AS Erzet, \" + 
\"       UPD_USER AS Ernam \" +
\"  FROM MSID_SALE_PROD \" +
\" WHERE SCAN_DATE = ? \" +
\"   AND CMP_CD = 'FG' \" +
\"   AND OP_CODE = 'FGA' \" +
\"ORDER BY SHP_GRP, WORK_ORDER\";

// 1만건씩 잘라서 전송        


final string SQL_SD_I_100_paging = 
    \"SELECT m.MATNR AS Matnr, \" +
    \"       m.SORTSEQUENCE AS Sortseq, \" +
    \"       m.STATUS AS Status, \" +
    \"       m.SIZEDESCRIPTION AS Sizedesc, \" +
    \"       m.FFS_CRTN_TYP_INNER AS CrtnTypInner, \" +
    \"       m.FFS_CRTN_TYP AS CrtnTyp, \" +
    \"       ml.FFS_CRTN_TYP_OVRD AS CrtnTypOvrd, \" +
    \"       f.FFS_CRTN_DESC_METRIC AS FfsCrtnDescMetric, \" +
    \"       f.FFS_CRTN_VOLUME AS FfsCrtnVolume, \" +
    \"       f.FFS_CRTN_VOLUME_UNIT AS FfsCrtnVolumeUnit, \" +
    \"       f.FFS_CRTN_WEIGHT AS FfsCrtnWeight, \" +
    \"       m.FFS_PACK_FACTOR AS PackFactor, \" +
    \"       m.FFS_NET_NET_WGHT AS NetNetWght, \" +
    \"       m.FFS_NET_WGHT AS NetWght, \" +
    \"       m.FFS_GROSS_WGHT AS GrossWght, \" +
    \"       m.FFS_WEIGHT_UNIT AS WeightUnit, \" +
    \"       m.UPC AS Upc, \" +
    \"       FORMAT(m.FFS_MARASZLFA1_CHNG_DTTM, 'yyyyMMddHHmmss') AS MaraChngDttm, \" +
    \"       FORMAT(m.FFS_CHNG_DTTM, 'yyyyMMddHHmmss') AS ChngDttm, \" +
    \"       FORMAT(m.FFS_SVR_SETUP_DTTM, 'yyyyMMddHHmmss') AS SvrSetupDttm \" +
    \"  FROM MARASZ m WITH (NOLOCK) \" +
    \"  LEFT JOIN MARASZLFA1 ml WITH (NOLOCK) \" +
    \"    ON m.MATNR = ml.MATNR \" +
    \"   AND m.SIZEDESCRIPTION = ml.SIZEDESCRIPTION \" +
    \"  LEFT JOIN FFSCRTN f WITH (NOLOCK) \" +
    \"    ON CASE \" +
    \"         WHEN ml.FFS_CRTN_TYP_OVRD IS NULL OR ml.FFS_CRTN_TYP_OVRD = '' \" +
    \"         THEN m.FFS_CRTN_TYP \" +
    \"         ELSE ml.FFS_CRTN_TYP_OVRD \" +
    \"       END = f.FFS_CRTN_TYP \" +
    \" WHERE m.FFS_CHNG_DTTM BETWEEN CONVERT(DATETIME, ?, 120) AND CONVERT(DATETIME, ?, 120) \" +
    \" ORDER BY m.MATNR ASC, m.SIZEDESCRIPTION ASC \" +
    \" OFFSET ? ROWS \" +
    \" FETCH NEXT ? ROWS ONLY \";

final string SQL_SD_I_101= 
    \"SELECT m.MATNR AS Matnr, \" +
    \"       m.SORTSEQUENCE AS Sortseq, \" +
    \"       m.STATUS AS Status, \" +
    \"       m.SIZEDESCRIPTION AS Sizedesc, \" +
    \"       m.FFS_CRTN_TYP_INNER AS CrtnTypInner, \" +
    \"       m.FFS_CRTN_TYP AS CrtnTyp, \" +
    \"       ml.FFS_CRTN_TYP_OVRD AS CrtnTypOvrd, \" +
    \"       f.FFS_CRTN_DESC_METRIC AS FfsCrtnDescMetric, \" +
    \"       f.FFS_CRTN_VOLUME AS FfsCrtnVolume, \" +
    \"       f.FFS_CRTN_VOLUME_UNIT AS FfsCrtnVolumeUnit, \" +
    \"       f.FFS_CRTN_WEIGHT AS FfsCrtnWeight, \" +
    \"       m.FFS_PACK_FACTOR AS PackFactor, \" +
    \"       m.FFS_NET_NET_WGHT AS NetNetWght, \" +
    \"       m.FFS_NET_WGHT AS NetWght, \" +
    \"       m.FFS_GROSS_WGHT AS GrossWght, \" +
    \"       m.FFS_WEIGHT_UNIT AS WeightUnit, \" +
    \"       m.UPC AS Upc, \" +
    \"       FORMAT(m.FFS_MARASZLFA1_CHNG_DTTM, 'yyyyMMddHHmmss') AS MaraChngDttm, \" +
    \"       FORMAT(m.FFS_CHNG_DTTM, 'yyyyMMddHHmmss') AS ChngDttm, \" +
    \"       FORMAT(m.FFS_SVR_SETUP_DTTM, 'yyyyMMddHHmmss') AS SvrSetupDttm \" +
    \"  FROM MARASZ m WITH (NOLOCK) \" +
    \"  LEFT JOIN MARASZLFA1 ml WITH (NOLOCK) \" +
    \"    ON m.MATNR = ml.MATNR \" +
    \"   AND m.SIZEDESCRIPTION = ml.SIZEDESCRIPTION \" +
    \"  LEFT JOIN FFSCRTN f WITH (NOLOCK) \" +
    \"    ON CASE \" +
    \"         WHEN ml.FFS_CRTN_TYP_OVRD IS NULL OR ml.FFS_CRTN_TYP_OVRD = '' \" +
    \"         THEN m.FFS_CRTN_TYP \" +
    \"         ELSE ml.FFS_CRTN_TYP_OVRD \" +
    \"       END = f.FFS_CRTN_TYP \" +
    \" WHERE m.FFS_CHNG_DTTM BETWEEN CONVERT(DATETIME, ?, 120) AND CONVERT(DATETIME, ?, 120) \" +
    \"   AND m.MATNR LIKE ? \" +  
    \" ORDER BY m.MATNR ASC, m.SIZEDESCRIPTION ASC \" ;
//     \" ORDER BY m.MATNR ASC, m.SIZEDESCRIPTION ASC \" +
//     \" OFFSET ? ROWS \" +
//     \" FETCH NEXT ? ROWS ONLY \";

// WMS Get Carton (UCC) Scan/ 출고 정보(Carton (UCC) Scan/ 출고 정보 SD-IF007 SD-I-090 - Mercury)
final string SQL_SD_I_090 = 
    \"SELECT A.LIFNR, A.EXIDV, A.VENUM, B.TKNUM, (CASE WHEN C.PO_REF = ' ' THEN B.EBELN ELSE C.PO_REF END) AS EBELN, \" +
    \"       B.EBELP, CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 112) + REPLACE(CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 8), ':', '') FFS_CHNG_DTTM  \" +
    \"  FROM SCANVEKP A WITH (NOLOCK) \" +
    \"       LEFT JOIN VEPO B WITH (NOLOCK) ON A.LIFNR = B.LIFNR AND A.VENUM = B.VENUM \" +
    \"       LEFT JOIN EKKO C WITH (NOLOCK) on B.EBELN = C.EBELN \" +
    \" WHERE A.FFS_CHNG_DTTM BETWEEN CONVERT(DATETIME, ?, 120) AND  CONVERT(DATETIME, ?, 120) \" ;
    
// FG-WMS get UCC GI scan - Mercury
final string SQL_SD_I_091_EBELN = 
    \"SELECT A.LIFNR, A.EXIDV, A.VENUM, B.TKNUM, (CASE WHEN C.PO_REF = ' ' THEN B.EBELN ELSE C.PO_REF END) AS EBELN, \" +
    \"       B.EBELP, CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 112) + REPLACE(CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 8), ':', '') FFS_CHNG_DTTM  \" +
    \"  FROM SCANVEKP A WITH (NOLOCK) \" +
    \"       LEFT JOIN VEPO B WITH (NOLOCK) ON A.LIFNR = B.LIFNR AND A.VENUM = B.VENUM \" +
    \"       LEFT JOIN EKKO C WITH (NOLOCK) on B.EBELN = C.EBELN \" +
    \" WHERE (CASE WHEN C.PO_REF = ' ' THEN B.EBELN ELSE C.PO_REF END) = ? \" + 
    \"   AND B.EBELP like ? \" ;

// FG-WMS get UCC GI scan - Mercury
final string SQL_SD_I_091_DATE= 
    \"SELECT A.LIFNR, A.EXIDV, A.VENUM, B.TKNUM, (CASE WHEN C.PO_REF = ' ' THEN B.EBELN ELSE C.PO_REF END) AS EBELN, \" +
    \"       B.EBELP, CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 112) + REPLACE(CONVERT(VARCHAR(8), A.FFS_CHNG_DTTM, 8), ':', '') FFS_CHNG_DTTM  \" +
    \"  FROM SCANVEKP A WITH (NOLOCK) \" +
    \"       LEFT JOIN VEPO B WITH (NOLOCK) ON A.LIFNR = B.LIFNR AND A.VENUM = B.VENUM \" +
    \"       LEFT JOIN EKKO C WITH (NOLOCK) on B.EBELN = C.EBELN \" +
    \" WHERE A.FFS_CHNG_DTTM >= ? AND A.FFS_CHNG_DTTM <= ? \";

// 출고 스캔 정보 수신(SD-IF012 SD-I-130_Mercury Get UCC from WMS - WMS에서 관리하는 UCC, 무게, 위치(section) 정보를 I/F - postgreSQL)
final string SQL_SD_I_130 = 
    \"select replace(scandate, '-', '') as Sdate, replace(scantime, ':', '') as Stime, ebeln as Ebeln, ebelp as Ebelp, exidv as Exidv, \" +
    \"       werks as Werks, lgort_f as LgortFr, lgort_t as LgortTo, rack as Lgpla, ctn_weight as Brgew \" +
    \"  from fgwms.dmsd_ucc_scan \" +
    \" where pistat = ? \";

final string SQL_SD_I_130_STAT = 
   \"update fgwms.dmsd_ucc_scan set pistat = ?, pidate = TO_CHAR(NOW(), 'YYYYMMDD'), pitime = TO_CHAR(NOW(), 'HH24MISS') \" +
    \"where pistat = 'R' \";

// FG-WMS get UCC GR scan to FG S.Loc SD-I-131
final string SQL_SD_I_131_EBELN = 
    \"select distinct replace(scandate, '-', '') as Sdate, replace(scantime, ':', '') as Stime, ebeln as Ebeln, ebelp as Ebelp, exidv as Exidv, \" +
    \"       werks as Werks, lgort_f as LgortFr, lgort_t as LgortTo, rack as Lgpla, ctn_weight as Brgew \" +
    \"  from fgwms.dmsd_ucc_scan \" +
    \" where pistat = 'R' and ebeln = ? and ebelp like ? \";
    
final string SQL_SD_I_131_DATE = 
    \"select distinct replace(scandate, '-', '') as Sdate, replace(scantime, ':', '') as Stime, ebeln as Ebeln, ebelp as Ebelp, exidv as Exidv, \" +
    \"       werks as Werks, lgort_f as LgortFr, lgort_t as LgortTo, rack as Lgpla, ctn_weight as Brgew \" +
    \"  from fgwms.dmsd_ucc_scan \" +
    \" where pistat = 'R' and CONCAT(replace(scandate, '-', ''), replace(scantime, ':', '')) BETWEEN ? AND ? \" ;

// final string SQL_SD_I_131_UPDATE = 
//    \"update fgwms.dmsd_ucc_scan set pistat = %s, pidate = %s, pitime = %s \" +
//     \"where scandate = %s and scantime = %s and ebeln = %s and ebelp = %s and exidv = %s \";   

final string SQL_SD_I_131_UPDATE = 
\"\"\"
UPDATE fgwms.dmsd_ucc_scan AS t
        SET 
            pistat = v.new_pistat,
            pidate = v.new_pidate,
            pitime = v.new_pitime
        FROM (VALUES %s) AS v(
            new_pistat, 
            new_pidate, 
            new_pitime, 
            target_scandate, 
            target_scantime, 
            target_ebeln, 
            target_ebelp, 
            target_exidv
        )
        WHERE t.scandate = v.target_scandate 
          AND t.scantime = (substr(v.target_scantime, 1, 2)||':'|| substr(v.target_scantime, 3, 2)||':'||substr(v.target_scantime, 5, 2))
          AND t.ebeln = v.target_ebeln 
          AND t.ebelp = v.target_ebelp 
          AND t.exidv = v.target_exidv
\"\"\";
                    
// python용 send UCC-UPC info to WMS(Mercury의 UCC와 ERP의 SO(PO) 전송 SD-IF013 SD-I-140 - postgreSQL)
final string SQL_SD_I_140_PYTHON = 
    \"INSERT INTO fgwms.dmsd_ucc_upc_info AS tgt \" +
    \"       ( exidv, eannr, ebeln, ebelp, j3asize, crtntyp, crtnqty, matnr, erdat, erzet, \" + 
    \"         crtn_wgt, box_wgt, grs_wgt, matnr_cs, zz_customer, zz_planning, zz_year, auart, audat, pistat, \" + 
    \"         pidate, pitime ) \" +
    \"VALUES %s \" +
    \"ON CONFLICT (exidv, eannr, ebeln, ebelp) \" +
    \"DO UPDATE SET \" +
    \"    j3asize = EXCLUDED.j3asize,         crtntyp = EXCLUDED.crtntyp, \" +
    \"    crtnqty = EXCLUDED.crtnqty,         matnr = EXCLUDED.matnr, \" +
    \"    erdat = EXCLUDED.erdat,             erzet = EXCLUDED.erzet, \" +
    \"    crtn_wgt = EXCLUDED.crtn_wgt,       box_wgt = EXCLUDED.box_wgt, \" +
    \"    grs_wgt = EXCLUDED.grs_wgt,         matnr_cs = EXCLUDED.matnr_cs, \" +
    \"    zz_customer = EXCLUDED.zz_customer, zz_planning = EXCLUDED.zz_planning, \" +
    \"    zz_year = EXCLUDED.zz_year,         auart = EXCLUDED.auart, \" +
    \"    audat = EXCLUDED.audat,             pistat = EXCLUDED.pistat, \" +
    \"    pidate = EXCLUDED.pidate,           pitime = EXCLUDED.pitime \";
    
// python용 send UCC-UPC info to WMS(Mercury의 UCC와 ERP의 SO(PO) 전송 SD-IF013 SD-I-141 - postgreSQL)
final string SQL_SD_I_141_PYTHON = 
    \"INSERT INTO fgwms.dmsd_ucc_upc_info AS tgt \" +
    \"       ( exidv, eannr, ebeln, ebelp, j3asize, crtntyp, crtnqty, matnr, erdat, erzet, \" + 
    \"         crtn_wgt, box_wgt, grs_wgt, matnr_cs, zz_customer, zz_planning, zz_year, auart, audat, \" + 
    \"         del_flag, fss_add_date, fss_add_time, fss_chng_date, fss_chng_time, \" +
    \"         pistat, pidate, pitime ) \" +
    \"VALUES %s \" +
    \"ON CONFLICT (exidv, eannr, ebeln, ebelp) \" +
    \"DO UPDATE SET \" +
    \"    j3asize = EXCLUDED.j3asize,                crtntyp = EXCLUDED.crtntyp, \" +
    \"    crtnqty = EXCLUDED.crtnqty,                matnr = EXCLUDED.matnr, \" +
    \"    erdat = EXCLUDED.erdat,                    erzet = EXCLUDED.erzet, \" +
    \"    crtn_wgt = EXCLUDED.crtn_wgt,              box_wgt = EXCLUDED.box_wgt, \" +
    \"    grs_wgt = EXCLUDED.grs_wgt,                matnr_cs = EXCLUDED.matnr_cs, \" +
    \"    zz_customer = EXCLUDED.zz_customer,        zz_planning = EXCLUDED.zz_planning, \" +
    \"    zz_year = EXCLUDED.zz_year,                auart = EXCLUDED.auart, \" +
    \"    audat = EXCLUDED.audat,                    del_flag = EXCLUDED.del_flag, \" +
    \"    fss_add_date = EXCLUDED.fss_add_date,      fss_add_time = EXCLUDED.fss_add_time, \" +
    \"    fss_chng_date = EXCLUDED.fss_chng_date,    fss_chng_time = EXCLUDED.fss_chng_time, \" +
    \"    pistat = EXCLUDED.pistat,                  pidate = EXCLUDED.pidate, \" +
    \"    pitime = EXCLUDED.pitime \";
 
// SD-I-020 Mercury Shipment 수신
final string SQL_SD_I_020 =  
    \" SELECT \" +
    \" \t\t LK.LIFNR AS Factory,  \" +
    \" \t\t LK.TKNUM AS Tknum,  \" +
    \" \t\t (CASE WHEN I.PO_REF = ' ' THEN LK.VBELN ELSE I.PO_REF END) AS PoNo, \" +
    \" \t\t LP.VGPOS AS PoItem,  \" +
    \" \t\t LK.PRONU AS InvoiceNo,  \" +
    \" \t\t CONVERT(VARCHAR(8), LK.PRODA, 112) AS InvoiceDate,  \" +
    \" \t\t LK.FFS_LSP_BKGN_NBR AS LspBkgnNbr,  \" +
    \" \t\t LK.WERKS AS Werks,  \" +
    \" \t\t LK.XBLNR AS Xblnr,  \" +
    \" \t\t LP.MATNR AS Matnr,  \" +
    \" \t\t LP.NTGEW AS Ntgew,  \" +
    \" \t\t LP.BRGEW AS Brgew,  \" +
    \" \t\t LP.VOLUM AS Volum,  \" +
    \" \t\t HU.LOT_NO AS LotNo,  \" +
    \" \t\t HU.GROSS_WEIGHT AS GrossWeight,  \" +
    \" \t\t HU.NET_WEIGHT AS NetWeight,  \" +
    \" \t\t HU.CRTN_QTY AS CtQty,  \" +
    \" \t\t HU.TOTAL_PRS AS ShoeQty,  \" +
    \" \t\t HU.UCC_FROM AS UccFrom,  \" +
    \" \t\t HU.UCC_TO AS UccTo, \" +
    \" \t\t CONVERT(VARCHAR(8), LP.ERDAT, 112) + REPLACE(CONVERT(VARCHAR(8), LP.ERDAT, 108), ':', '') AS ERDAT_LO  \" +
    \"   FROM LIPS LP WITH (NOLOCK) \" +
    \"   LEFT JOIN LIKP LK WITH (NOLOCK) ON LK.TKNUM = LP.TKNUM AND LK.VBELN = LP.VBELN \" +
    \"   LEFT JOIN ( \" +
    \" \t\t\t\tSELECT \" +
    \" \t\t\t\tMAX(VP.EBELN) AS EBELN, MAX(VP.EBELP) AS EBELP, VP.TKNUM, MIN(VK.VENUM) AS UCC_FROM, MAX(VK.VENUM) AS UCC_TO, \" +
    \" \t\t\t\tMAX(VK.SIGNI) AS SIGNI, MAX(VK.QPLOS) AS LOT_NO, SUM(VK.BRGEW) AS GROSS_WEIGHT, SUM(VK.NTGEW) AS NET_WEIGHT, \" +
    \" \t\t\t\tCOUNT(DISTINCT VP.VENUM) AS CRTN_QTY, SUM(VP.FFS_CRTN_QTY) AS TOTAL_PRS \" +
    \" \t\t\t\tFROM \" +
    \" \t\t\t\tVEPO VP WITH (NOLOCK) \" +
    \" \t\t\t\tLEFT JOIN VEKP VK WITH (NOLOCK) ON VK.VENUM = VP.VENUM AND VK.LIFNR = VP.LIFNR \" +
    \" \t\t\t\tGROUP BY VP.TKNUM \" +
    \" \t\t\t  ) HU \" +
    \"     ON HU.TKNUM = LK.TKNUM \" +
    \"   LEFT JOIN EKKO I WITH (NOLOCK) ON LK.VBELN = I.EBELN \" +
    \"  WHERE LP.VBELN = HU.EBELN \" +
    \"    AND LP.VGPOS = HU.EBELP \" +
    \"    AND ( LP.ERDAT >= ? AND LP.ERDAT <= ? ) \" +
    \"  ORDER BY LK.VBELN, LP.MATNR \";
    
// SD-I-021 FG-WMS get UCC GR scan to FG S.Loc
final string SQL_SD_I_021_EBELN =
    \" WITH SHIPMENT_LINE AS ( \" +
    \"     SELECT \" +
    \"         LK.LIFNR, \" +
    \"         LK.TKNUM, \" +
    \"         LK.VBELN, \" +
    \"         I.PO_REF, \" +
    \"         LP.VGPOS, \" +
    \"         LK.PRONU, \" +
    \"         LK.PRODA, \" +
    \"         LK.FFS_LSP_BKGN_NBR, \" +
    \"         LK.WERKS, \" +
    \"         LK.XBLNR, \" +
    \"         LP.MATNR, \" +
    \"         LP.NTGEW, \" +
    \"         LP.BRGEW, \" +
    \"         LP.VOLUM, \" +
    \"         LP.BOOKINGREQUESTID, \" +
    \"         LP.ERDAT \" +
    \"     FROM LIPS LP WITH (NOLOCK) \" +
    \"     LEFT JOIN LIKP LK WITH (NOLOCK) ON LK.TKNUM = LP.TKNUM AND LK.VBELN = LP.VBELN \" +
    \"     LEFT JOIN EKKO I WITH (NOLOCK) ON LK.VBELN = I.EBELN \" +
    \"     WHERE ( \" +
    \" (I.PO_REF IN ('', ' ') \" +
    \" AND LK.VBELN = ?) \" +
    \" OR \" +
    \" (I.PO_REF NOT IN ('', ' ') \" +
    \" AND I.PO_REF = ?) \" +
    \" ) \" +
    \" AND LP.VGPOS LIKE ? \" +
    \" ), \" +
    \" HU AS ( \" +
    \" SELECT \" +
    \" MAX(VP.EBELN) AS EBELN, \" +
    \" MAX(VP.EBELP) AS EBELP, \" +
    \" VP.TKNUM, \" +
    \" MIN(VK.VENUM) AS UCC_FROM, \" +
    \" MAX(VK.VENUM) AS UCC_TO, \" +
    \" MAX(VK.SIGNI) AS SIGNI, \" +
    \" MAX(VK.QPLOS) AS LOT_NO, \" +
    \" SUM(VK.BRGEW) AS GROSS_WEIGHT, \" +
    \" SUM(VK.NTGEW) AS NET_WEIGHT, \" +
    \" COUNT(DISTINCT VP.VENUM) AS CRTN_QTY, \" +
    \" SUM(VP.FFS_CRTN_QTY) AS TOTAL_PRS \" +
    \" FROM VEPO VP WITH (NOLOCK) \" +
    \" LEFT JOIN VEKP VK WITH (NOLOCK) ON VK.VENUM = VP.VENUM AND VK.LIFNR = VP.LIFNR \" +
    \" WHERE EXISTS ( SELECT 1 FROM SHIPMENT_LINE SL WHERE SL.TKNUM = VP.TKNUM ) \" +
    \" GROUP BY VP.TKNUM \" +
    \" ) \" +
    \" SELECT \" +
    \" SL.LIFNR AS Factory, \" +
    \" SL.TKNUM AS Tknum, \" +
    \" (CASE \" +
    \" WHEN SL.PO_REF = ' ' \" +
    \" THEN SL.VBELN \" +
    \" ELSE SL.PO_REF \" +
    \" END) AS PoNo, \" +
    \" SL.VGPOS AS PoItem, \" +
    \" SL.PRONU AS InvoiceNo, \" +
    \" CONVERT(VARCHAR(8), SL.PRODA, 112) AS InvoiceDate, \" +
    \" SL.FFS_LSP_BKGN_NBR AS LspBkgnNbr, \" +
    \" SL.WERKS AS Werks, \" +
    \" SL.XBLNR AS Xblnr, \" +
    \" SL.MATNR AS Matnr, \" +
    \" SL.NTGEW AS Ntgew, \" +
    \" SL.BRGEW AS Brgew, \" +
    \" SL.VOLUM AS Volum, \" +
    \" HU.LOT_NO AS LotNo, \" +
    \" HU.GROSS_WEIGHT AS GrossWeight, \" +
    \" HU.NET_WEIGHT AS NetWeight, \" +
    \" HU.CRTN_QTY AS CtQty, \" +
    \" HU.TOTAL_PRS AS ShoeQty, \" +
    \" HU.UCC_FROM AS UccFrom, \" +
    \" HU.UCC_TO AS UccTo, \" +
    \" SL.BOOKINGREQUESTID, \" +
    \" BK.FFS_LSP_CD, \" +
    \" LS.FFS_LSP_DESC, \" +
    \" CONVERT(VARCHAR(8), SL.ERDAT, 112) + REPLACE(CONVERT(VARCHAR(8), SL.ERDAT, 108), ':', '') AS ERDAT_LO \" +
    \" FROM SHIPMENT_LINE SL \" +
    \" LEFT JOIN HU ON HU.TKNUM = SL.TKNUM \" +
    \" LEFT JOIN FFSLSPBOOKINGREQUEST BK WITH (NOLOCK) ON SL.BOOKINGREQUESTID = BK.BOOKINGREQUESTID \" +
    \" LEFT JOIN LSPLST LS WITH (NOLOCK) ON BK.FFS_LSP_CD = LS.FFS_LSP_CD \" +
    \" WHERE SL.VBELN = HU.EBELN \" +
    \" AND SL.VGPOS = HU.EBELP \" +
    \" ORDER BY SL.VBELN, SL.MATNR \";


    
final string SQL_SD_I_021_DATE=  
    \" WITH SHIPMENT_LINE AS ( \" + 
    \" SELECT \" + 
    \" \tLP.ERDAT, \" + 
    \" \tLK.LIFNR, \" + 
    \" \tLK.TKNUM, \" + 
    \" \tCASE \" + 
    \" \t\tWHEN ISNULL(LTRIM(RTRIM(I.PO_REF)), '') = '' THEN LK.VBELN \" + 
    \" \t\tELSE I.PO_REF \" + 
    \" \tEND AS PO_NUMBER, \" + 
    \" \tLP.VGPOS AS PO_ITEM, \" + 
    \" \tLK.PRONU, \" + 
    \" \tLK.PRODA, \" + 
    \" \tLK.FFS_LSP_BKGN_NBR, \" + 
    \" \tLK.WERKS, \" + 
    \" \tLK.XBLNR, \" + 
    \" \tLP.MATNR, \" + 
    \" \tLP.NTGEW, \" + 
    \" \tLP.BRGEW, \" + 
    \" \tLP.VOLUM, \" + 
    \" \tLK.VBELN, \" + 
    \" \tLP.BOOKINGREQUESTID \" + 
    \" FROM \" + 
    \" \tLIPS LP WITH (NOLOCK) \" + 
    \" INNER JOIN LIKP LK WITH (NOLOCK) \" + 
    \" ON \" + 
    \" \tLK.TKNUM = LP.TKNUM \" + 
    \" \tAND LK.VBELN = LP.VBELN \" + 
    \" LEFT JOIN EKKO I WITH (NOLOCK) \" + 
    \" ON \" + 
    \" \tLK.VBELN = I.EBELN \" + 
    \" WHERE \" + 
    \" \t(LP.ERDAT >= CONVERT(DATETIME, ?) \" + 
    \" AND LP.ERDAT < CONVERT(DATETIME, ?)) \" + 
    \" \tOR  \" + 
    \" (LK.PRODA >= CONVERT(DATETIME, ?) \" + 
    \" \t\tAND LK.PRODA < CONVERT(DATETIME, ?)) \" + 
    \" ), \" + 
    \" HU_BY_PO_ITEM AS ( \" + 
    \" SELECT \" + 
    \" \tVP.TKNUM, \" + 
    \" \tCASE \" + 
    \" \t\tWHEN ISNULL(LTRIM(RTRIM(EK.PO_REF)), '') = '' THEN VP.EBELN \" + 
    \" \t\tELSE EK.PO_REF \" + 
    \" \tEND AS PO_NUMBER, \" + 
    \" \tVP.EBELP AS PO_ITEM, \" + 
    \" \tMIN(VK.VENUM) AS UCC_FROM, \" + 
    \" \tMAX(VK.VENUM) AS UCC_TO, \" + 
    \" \tMAX(VK.SIGNI) AS SIGNI, \" + 
    \" \tMAX(VK.QPLOS) AS LOT_NO, \" + 
    \" \tSUM(ISNULL(VK.BRGEW, 0)) AS GROSS_WEIGHT, \" + 
    \" \tSUM(ISNULL(VK.NTGEW, 0)) AS NET_WEIGHT, \" + 
    \" \tCOUNT(DISTINCT VP.VENUM) AS CRTN_QTY, \" + 
    \" \tSUM(ISNULL(VP.FFS_CRTN_QTY, 0)) AS TOTAL_PRS \" + 
    \" FROM \" + 
    \" \tVEPO VP WITH (NOLOCK) \" + 
    \" LEFT JOIN VEKP VK WITH (NOLOCK) \" + 
    \" ON \" + 
    \" \tVK.VENUM = VP.VENUM \" + 
    \" \tAND VK.LIFNR = VP.LIFNR \" + 
    \" LEFT JOIN EKKO EK WITH (NOLOCK) \" + 
    \" ON \" + 
    \" \tVP.EBELN = EK.EBELN \" + 
    \" GROUP BY \" + 
    \" \tVP.TKNUM, \" + 
    \" \tCASE \" + 
    \" \t\tWHEN ISNULL(LTRIM(RTRIM(EK.PO_REF)), '') = '' THEN VP.EBELN \" + 
    \" \t\tELSE EK.PO_REF \" + 
    \" \tEND, \" + 
    \" \tVP.EBELP \" + 
    \" ), \" + 
    \" SHIPMENT_SUMMARY AS ( \" + 
    \" SELECT \" + 
    \" \tTKNUM, \" + 
    \" \tCOUNT(DISTINCT CONCAT(PO_NUMBER, '-', PO_ITEM)) AS PO_ITEM_COUNT \" + 
    \" FROM \" + 
    \" \tHU_BY_PO_ITEM WITH (NOLOCK) \" + 
    \" GROUP BY \" + 
    \" \tTKNUM \" + 
    \" ) \" + 
    \" SELECT \" + 
    \"     SL.LIFNR AS FACTORY, \" + 
    \"     SL.TKNUM AS TKNUM, \" + 
    \"     SL.PO_NUMBER AS PONO, \" + 
    \"     SL.PO_ITEM AS POITEM, \" + 
    \"     SS.PO_ITEM_COUNT, \" + 
    \"     SL.PRONU AS INVOICENO, \" + 
    \"     CONVERT(VARCHAR(8), SL.PRODA, 112) AS INVOICEDATE, \" + 
    \"     SL.FFS_LSP_BKGN_NBR AS LSPBKGNNBR, \" + 
    \"     SL.WERKS AS WERKS, \" + 
    \"     SL.XBLNR AS XBLNR, \" + 
    \"     SL.MATNR AS MATNR, \" + 
    \"     SL.NTGEW AS NTGEW, \" + 
    \"     SL.BRGEW AS BRGEW, \" + 
    \"     SL.VOLUM AS VOLUM, \" + 
    \"     HU.LOT_NO AS LOTNO, \" + 
    \"     HU.GROSS_WEIGHT AS GROSSWEIGHT, \" + 
    \"     HU.NET_WEIGHT AS NETWEIGHT, \" + 
    \"     HU.CRTN_QTY AS CTQTY, \" + 
    \"     HU.TOTAL_PRS AS SHOEQTY, \" + 
    \"     HU.UCC_FROM AS UCCFROM, \" + 
    \"     HU.UCC_TO AS UCCTO, \" + 
    \" \t  SL.BOOKINGREQUESTID, \" + 
    \" \t  BK.FFS_LSP_CD, \" + 
    \" \t  LS.FFS_LSP_DESC, \" + 
    \"     CONVERT(VARCHAR(8), SL.ERDAT, 112) + REPLACE(CONVERT(VARCHAR(8), SL.ERDAT, 108), ':', '') AS ERDAT_LO  \" +
    \" FROM \" + 
    \" \tSHIPMENT_LINE SL WITH (NOLOCK) \" + 
    \" INNER JOIN HU_BY_PO_ITEM HU WITH (NOLOCK) \" + 
    \" ON \" + 
    \" \tHU.TKNUM = SL.TKNUM \" + 
    \" \tAND HU.PO_NUMBER = SL.PO_NUMBER \" + 
    \" \tAND CAST(HU.PO_ITEM AS VARCHAR(20)) = CAST(SL.PO_ITEM AS VARCHAR(20)) \" + 
    \" INNER JOIN SHIPMENT_SUMMARY SS WITH (NOLOCK) \" + 
    \" ON \" + 
    \" \tSS.TKNUM = SL.TKNUM \" + 
    \" LEFT JOIN FFSLSPBOOKINGREQUEST BK WITH (NOLOCK) \" + 
    \" ON \" + 
    \" \tSL.BOOKINGREQUESTID = BK.BOOKINGREQUESTID \" + 
    \" LEFT JOIN LSPLST LS WITH (NOLOCK) \" + 
    \" ON \" + 
    \" \tBK.FFS_LSP_CD = LS.FFS_LSP_CD \" + 
    \" ORDER BY \" + 
    \" \tSL.TKNUM, \" + 
    \" \tSL.PO_NUMBER, \" + 
    \" \tTRY_CAST(SL.PO_ITEM AS INT), \" + 
    \" \tSL.MATNR \" ;

    
// SD-I-170: FPInfo (FGA 생산 계획)
final string SQL_SD_I_170 = 
    \"SELECT \" +
    \"    werks, ebeln, ebelp, aps_plan_date, arbpl, \" +
    \"    fga_line, start_date, end_date, matnr, qty, \" +
    \"    meins \" +
    \"FROM csg.dro_sd_fga_fp_plan \" +
    \"WHERE pistat = ?\";   
    
// SD-I-170: FPInfo UPDATE (성공 시 R → S)
final string SQL_SD_I_170_UP = 
    \"UPDATE csg.dro_sd_fga_fp_plan \" +
    \"SET pistat = 'S', \" +
    \"    PICODE = 'SD-I-170', \" +
    \"    PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"    PITIME = TO_CHAR(SYSDATE, 'HH24MISS') \" +
    \"WHERE werks = ? \" +
    \"  AND ebeln = ? \" +
    \"  AND ebelp = ? \" +
    \"  AND aps_plan_date = ? \" +
    \"  AND arbpl = ? \" +
    \"  AND fga_line = ? \" +
    \"  AND pistat = 'R'\";      
    
// SD-I-171: FPInfo (FGA 생산 계획)
final string SQL_SD_I_171 = 
    \"SELECT \" +
    \"    werks, ebeln, ebelp, aps_plan_date, arbpl, \" +
    \"    fga_line, start_date, end_date, matnr, qty, \" +
    \"    meins \" +
    \"FROM csg.dro_sd_fga_fp_plan \" +
    \"WHERE werks like ? and aps_plan_date = ?\";   
",
    "$Type": "dr.APLProfileData",
    "$Version": 1.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1
}