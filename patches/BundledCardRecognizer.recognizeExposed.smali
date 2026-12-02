.method public final recognizeExposed(Landroid/graphics/Bitmap;IIIII)Lkotlin/Pair;
    .registers 26
    :L0000
    move-object/from16 v0, v19
    :L0002
    move/from16 v2, v23
    :L0004
    move/from16 v4, v24
    :L0006
    invoke-virtual {v0}, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->getReady()Z
    :L0009
    move-result v1
    :L000a
    const/4 v12, 0
    :L000b
    if-eqz v1, :L015b
    :L000d
    const/16 v1, 32
    :L000f
    if-lt v2, v1, :L015b
    :L0011
    const/16 v1, 44
    :L0013
    if-lt v4, v1, :L015b
    :L0015
    if-ltz v21, :L015b
    :L0017
    if-ltz v22, :L015b
    :L0019
    add-int v1, v21, v2
    :L001b
    invoke-virtual/range {v20 .. v20}, Landroid/graphics/Bitmap;->getWidth()I
    :L001e
    move-result v3
    :L001f
    if-gt v1, v3, :L0158
    :L0021
    add-int v1, v22, v4
    :L0023
    invoke-virtual/range {v20 .. v20}, Landroid/graphics/Bitmap;->getHeight()I
    :L0026
    move-result v3
    :L0027
    if-le v1, v3, :L002d
    :L0029
    move-object/from16 v18, v12
    :L002b
    goto/16 :L015d
    :L002d
    const/16 v10, 384
    :L002f
    const/4 v11, 0
    :L0030
    const v6, 1027101164
    :L0033
    const v7, 1052938076
    :L0036
    const/4 v8, 0
    :L0037
    const/4 v9, 0
    :L0038
    move-object/from16 v5, v20
    :L003a
    move/from16 v1, v21
    :L003c
    move/from16 v3, v22
    :L003e
    move/from16 v8, v25
    add-int/lit8 v8, v8, -2
    int-to-float v9, v8
    int-to-float v8, v4
    div-float/2addr v9, v8
    const v8, 1049582633
    invoke-static {v8, v9}, Ljava/lang/Math;->min(FF)F
    move-result v9
    const v8, 1017370378
    invoke-static/range {v1 .. v9}, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->recognizeSeparatedCorners$corner(IIIILandroid/graphics/Bitmap;FFFF)Lcom/retq/solitairebot/vision/BundledCardRecognizer$Mask;
    :L0041
    move-result-object v6
    :L0042
    if-nez v6, :L0045
    :L0044
    return-object v12
    :L0045
    move-object v13, v6
    :L0046
    const/16 v10, 384
    :L0048
    const/4 v11, 0
    :L0049
    const v6, 1059145646
    :L004c
    const v7, 1064766013
    :L004f
    const/4 v8, 0
    :L0050
    const/4 v9, 0
    :L0051
    move-object/from16 v5, v20
    :L0053
    move/from16 v1, v21
    :L0055
    move/from16 v3, v22
    :L0057
    move/from16 v2, v23
    :L0059
    move/from16 v4, v24
    :L005b
    move/from16 v8, v25
    add-int/lit8 v8, v8, -2
    int-to-float v9, v8
    int-to-float v8, v4
    div-float/2addr v9, v8
    const v8, 1049582633
    invoke-static {v8, v9}, Ljava/lang/Math;->min(FF)F
    move-result v9
    const v8, 1017370378
    invoke-static/range {v1 .. v9}, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->recognizeSeparatedCorners$corner(IIIILandroid/graphics/Bitmap;FFFF)Lcom/retq/solitairebot/vision/BundledCardRecognizer$Mask;
    :L005e
    move-result-object v6
    :L005f
    if-nez v6, :L0062
    :L0061
    return-object v12
    :L0062
    move-object v10, v6
    :L0063
    iget-object v1, v0, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->library:Lcom/retq/solitairebot/vision/BundledCardRecognizer$Library;
    :L0065
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/BundledCardRecognizer$Library;->getRanks()Ljava/util/List;
    :L0068
    move-result-object v1
    :L0069
    invoke-direct {v0, v13, v1}, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->ranked(Lcom/retq/solitairebot/vision/BundledCardRecognizer$Mask;Ljava/util/List;)Lcom/retq/solitairebot/vision/BundledCardRecognizer$RankedMatch;
    :L006c
    move-result-object v1
    :L006d
    if-nez v1, :L0070
    :L006f
    return-object v12
    :L0070
    move-object v11, v1
    :L0071
    invoke-virtual {v11}, Lcom/retq/solitairebot/vision/BundledCardRecognizer$RankedMatch;->strict()Lcom/retq/solitairebot/vision/BundledCardRecognizer$Match;
    :L0074
    move-result-object v14
    :L0075
    if-nez v14, :L009d
    return-object v12
    :L009d
    invoke-direct {v0, v10}, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->classifySuit(Lcom/retq/solitairebot/vision/BundledCardRecognizer$Mask;)Lcom/retq/solitairebot/vision/BundledCardRecognizer$Match;
    :L00a0
    move-result-object v1
    :L00a1
    if-nez v1, :L00a4
    :L00a3
    return-object v12
    :L00a4
    move-object v15, v1
    :L00a5
    const/16 v16, 0
    move-object/from16 v18, v12
    move-object v1, v14
    :L00f5
    sget-object v2, Lcom/retq/solitairebot/core/Card;->Companion:Lcom/retq/solitairebot/core/Card$Companion;
    :L00f7
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/BundledCardRecognizer$Match;->getLabel()Ljava/lang/String;
    :L00fa
    move-result-object v3
    :L00fb
    invoke-virtual {v15}, Lcom/retq/solitairebot/vision/BundledCardRecognizer$Match;->getLabel()Ljava/lang/String;
    :L00fe
    move-result-object v4
    :L00ff
    new-instance v5, Ljava/lang/StringBuilder;
    :L0101
    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V
    :L0104
    invoke-virtual {v5, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L0107
    move-result-object v3
    :L0108
    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L010b
    move-result-object v3
    :L010c
    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    :L010f
    move-result-object v3
    :L0110
    invoke-virtual {v2, v3}, Lcom/retq/solitairebot/core/Card$Companion;->parse(Ljava/lang/String;)Lcom/retq/solitairebot/core/Card;
    :L0113
    move-result-object v2
    :L0114
    if-nez v2, :L0117
    :L0116
    return-object v18
    :L0117
    invoke-static {v2, v13}, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->recognizeSeparatedCorners$agrees(Lcom/retq/solitairebot/core/Card;Lcom/retq/solitairebot/vision/BundledCardRecognizer$Mask;)Z
    :L011a
    move-result v3
    :L011b
    if-eqz v3, :L0157
    :L011d
    invoke-static {v2, v10}, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->recognizeSeparatedCorners$agrees(Lcom/retq/solitairebot/core/Card;Lcom/retq/solitairebot/vision/BundledCardRecognizer$Mask;)Z
    :L0120
    move-result v3
    :L0121
    if-eqz v3, :L0157
    :L0123
    const/4 v3, 0
    :L0124
    if-eqz v16, :L0133
    :L0126
    move-object/from16 v4, v16
    :L0128
    const/4 v5, 0
    :L0129
    invoke-static {v2, v4}, Lcom/retq/solitairebot/vision/BundledCardRecognizer;->recognizeSeparatedCorners$agrees(Lcom/retq/solitairebot/core/Card;Lcom/retq/solitairebot/vision/BundledCardRecognizer$Mask;)Z
    :L012c
    move-result v6
    :L012d
    const/4 v4, 1
    :L012e
    xor-int/lit8 v5, v6, 1
    :L0130
    if-ne v5, v4, :L0133
    :L0132
    move v3, v4
    :L0133
    if-eqz v3, :L0136
    :L0135
    goto :L0157
    :L0136
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/BundledCardRecognizer$Match;->getScore()F
    :L0139
    move-result v3
    :L013a
    invoke-virtual {v15}, Lcom/retq/solitairebot/vision/BundledCardRecognizer$Match;->getScore()F
    :L013d
    move-result v4
    :L013e
    invoke-virtual {v11}, Lcom/retq/solitairebot/vision/BundledCardRecognizer$RankedMatch;->getBest()Lcom/retq/solitairebot/vision/BundledCardRecognizer$Match;
    :L0141
    move-result-object v5
    :L0142
    invoke-virtual {v5}, Lcom/retq/solitairebot/vision/BundledCardRecognizer$Match;->getScore()F
    :L0145
    move-result v5
    :L0146
    invoke-static {v4, v5}, Ljava/lang/Math;->min(FF)F
    :L0149
    move-result v4
    :L014a
    invoke-static {v3, v4}, Ljava/lang/Math;->min(FF)F
    :L014d
    move-result v3
    :L014e
    invoke-static {v3}, Ljava/lang/Float;->valueOf(F)Ljava/lang/Float;
    :L0151
    move-result-object v3
    :L0152
    invoke-static {v2, v3}, Lkotlin/TuplesKt;->to(Ljava/lang/Object;Ljava/lang/Object;)Lkotlin/Pair;
    :L0155
    move-result-object v3
    :L0156
    return-object v3
    :L0157
    return-object v18
    :L0158
    move-object/from16 v18, v12
    :L015a
    goto :L015d
    :L015b
    move-object/from16 v18, v12
    :L015d
    return-object v18
    :L015e
.end method
