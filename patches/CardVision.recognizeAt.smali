.method private final recognizeAt(Landroid/graphics/Bitmap;IIIII)Lcom/retq/solitairebot/vision/CardPosition;
    .registers 29
    :L0000
    move-object/from16 v0, v22
    :L0002
    move/from16 v4, v26
    :L0004
    move/from16 v5, v27
    :L0006
    move/from16 v9, v28
    :L0008
    const/16 v1, 20
    :L000a
    if-lt v4, v1, :L033e
    :L000c
    const/16 v1, 30
    :L000e
    if-ge v5, v1, :L0016
    :L0010
    move-object/from16 v11, v23
    :L0012
    const/16 v19, 0
    :L0014
    goto/16 :L0342
    :L0016
    const/4 v1, 0
    :L0017
    div-int/lit8 v2, v5, 30
    :L0019
    const/4 v11, 1
    :L001a
    invoke-static {v11, v2}, Ljava/lang/Math;->max(II)I
    :L001d
    move-result v2
    :L001e
    const/4 v3, 5
    :L001f
    invoke-static {v3, v2}, Ljava/lang/Math;->min(II)I
    :L0022
    move-result v12
    :L0023
    const/4 v13, 0
    :L0024
    invoke-static {v13}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    :L0027
    move-result-object v2
    :L0028
    invoke-static {v2}, Lkotlin/collections/CollectionsKt;->listOf(Ljava/lang/Object;)Ljava/util/List;
    :L002b
    move-result-object v2
    :L002c
    check-cast v2, Ljava/util/Collection;
    :L002e
    new-instance v3, Lkotlin/ranges/IntRange;
    :L0030
    invoke-direct {v3, v11, v12}, Lkotlin/ranges/IntRange;-><init>(II)V
    :L0033
    check-cast v3, Ljava/lang/Iterable;
    :L0035
    const/4 v6, 0
    :L0036
    new-instance v7, Ljava/util/ArrayList;
    :L0038
    invoke-direct {v7}, Ljava/util/ArrayList;-><init>()V
    :L003b
    check-cast v7, Ljava/util/Collection;
    :L003d
    move-object v8, v3
    :L003e
    const/4 v14, 0
    :L003f
    invoke-interface {v8}, Ljava/lang/Iterable;->iterator()Ljava/util/Iterator;
    :L0042
    move-result-object v15
    :L0043
    invoke-interface {v15}, Ljava/util/Iterator;->hasNext()Z
    :L0046
    move-result v16
    :L0047
    if-eqz v16, :L007c
    :L0049
    move-object/from16 v16, v15
    :L004b
    check-cast v16, Lkotlin/collections/IntIterator;
    :L004d
    invoke-virtual/range {v16 .. v16}, Lkotlin/collections/IntIterator;->nextInt()I
    :L0050
    move-result v16
    :L0051
    move/from16 v17, v16
    :L0053
    const/16 v18, 0
    :L0055
    const/16 v19, 0
    :L0057
    const/4 v10, 2
    :L0058
    new-array v10, v10, [Ljava/lang/Integer;
    :L005a
    move/from16 v20, v13
    :L005c
    move/from16 v13, v17
    :L005e
    move/from16 v17, v11
    :L0060
    neg-int v11, v13
    :L0061
    invoke-static {v11}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    :L0064
    move-result-object v11
    :L0065
    aput-object v11, v10, v20
    :L0067
    invoke-static {v13}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    :L006a
    move-result-object v11
    :L006b
    aput-object v11, v10, v17
    :L006d
    invoke-static {v10}, Lkotlin/collections/CollectionsKt;->listOf([Ljava/lang/Object;)Ljava/util/List;
    :L0070
    move-result-object v10
    :L0071
    check-cast v10, Ljava/lang/Iterable;
    :L0073
    nop
    :L0074
    invoke-static {v7, v10}, Lkotlin/collections/CollectionsKt;->addAll(Ljava/util/Collection;Ljava/lang/Iterable;)Z
    :L0077
    move/from16 v11, v17
    :L0079
    move/from16 v13, v20
    :L007b
    goto :L0043
    :L007c
    move/from16 v17, v11
    :L007e
    move/from16 v20, v13
    :L0080
    const/16 v19, 0
    :L0082
    check-cast v7, Ljava/util/List;
    :L0084
    nop
    :L0085
    check-cast v7, Ljava/lang/Iterable;
    :L0087
    invoke-static {v2, v7}, Lkotlin/collections/CollectionsKt;->plus(Ljava/util/Collection;Ljava/lang/Iterable;)Ljava/util/List;
    :L008a
    move-result-object v10
    :L008b
    int-to-float v2, v9
    :L008c
    int-to-float v3, v5
    :L008d
    iget-boolean v6, v0, Lcom/retq/solitairebot/vision/CardVision;->automaticMode:Z
    if-eqz v6, :overlap_legacy_gate
    const v6, 1043878380
    goto :overlap_gate_ready
    :overlap_legacy_gate
    const v6, 1056629064
    :overlap_gate_ready
    :L0090
    mul-float/2addr v3, v6
    :L0091
    cmpl-float v2, v2, v3
    :L0093
    const v11, 953267991
    :L0096
    if-ltz v2, :L0192
    :L0098
    invoke-interface {v10}, Ljava/util/List;->iterator()Ljava/util/Iterator;
    :L009b
    move-result-object v13
    :L009c
    move-object v14, v1
    :L009d
    invoke-interface {v13}, Ljava/util/Iterator;->hasNext()Z
    :L00a0
    move-result v1
    :L00a1
    if-eqz v1, :L018b
    :L00a3
    invoke-interface {v13}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    :L00a6
    move-result-object v1
    :L00a7
    check-cast v1, Ljava/lang/Number;
    :L00a9
    invoke-virtual {v1}, Ljava/lang/Number;->intValue()I
    :L00ac
    move-result v15
    :L00ad
    add-int v3, v25, v15
    :L00af
    if-ltz v24, :L017e
    :L00b1
    if-ltz v3, :L017e
    :L00b3
    add-int v1, v24, v4
    :L00b5
    invoke-virtual/range {v23 .. v23}, Landroid/graphics/Bitmap;->getWidth()I
    :L00b8
    move-result v2
    :L00b9
    if-gt v1, v2, :L017e
    :L00bb
    add-int v1, v3, v5
    :L00bd
    invoke-virtual/range {v23 .. v23}, Landroid/graphics/Bitmap;->getHeight()I
    :L00c0
    move-result v2
    :L00c1
    if-le v1, v2, :L00cb
    :L00c3
    move/from16 v2, v24
    :L00c5
    move/from16 v18, v11
    :L00c7
    move-object/from16 v11, v23
    :L00c9
    goto/16 :L0185
    :L00cb
    iget-boolean v1, v0, Lcom/retq/solitairebot/vision/CardVision;->automaticMode:Z
    :L00cd
    if-eqz v1, :L00ec
    :L00cf
    iget-object v1, v0, Lcom/retq/solitairebot/vision/CardVision;->templates:Lcom/retq/solitairebot/vision/GlyphTemplates;
    :L00d1
    int-to-float v2, v9
    :L00d2
    int-to-float v6, v5
    :L00d3
    const v7, 1065017672
    :L00d6
    mul-float/2addr v6, v7
    :L00d7
    cmpl-float v2, v2, v6
    :L00d9
    if-ltz v2, :L00de
    :L00db
    move/from16 v7, v17
    :L00dd
    goto :L00e0
    :L00de
    move/from16 v7, v20
    :L00e0
    move-object/from16 v2, v23
    :L00e2
    move v6, v5
    :L00e3
    move v5, v4
    :L00e4
    move v4, v3
    :L00e5
    move/from16 v3, v24
    :L00e7
    if-nez v7, :overlap_full_face
    if-ltz v15, :overlap_reject
    sub-int v7, v9, v15
    if-lez v7, :overlap_reject
    invoke-virtual/range {v1 .. v7}, Lcom/retq/solitairebot/vision/GlyphTemplates;->recognizeAutomaticExposed(Landroid/graphics/Bitmap;IIIII)Lkotlin/Pair;
    move-result-object v1
    goto :L00ef
    :overlap_full_face
    invoke-virtual/range {v1 .. v7}, Lcom/retq/solitairebot/vision/GlyphTemplates;->recognizeAutomatic(Landroid/graphics/Bitmap;IIIIZ)Lkotlin/Pair;
    :L00ea
    move-result-object v1
    :L00eb
    goto :L00ef
    :L00ec
    move v4, v3
    :L00ed
    move-object/from16 v1, v19
    :L00ef
    if-nez v1, :L010a
    :L00f1
    iget-boolean v2, v0, Lcom/retq/solitairebot/vision/CardVision;->automaticMode:Z
    if-eqz v2, :overlap_legacy_fallback
    int-to-float v2, v9
    move/from16 v6, v27
    int-to-float v3, v6
    const v7, 1065017672
    mul-float/2addr v3, v7
    cmpl-float v2, v2, v3
    if-gez v2, :overlap_legacy_fallback
    :overlap_reject
    move/from16 v5, v27
    goto/16 :L0102
    :overlap_legacy_fallback
    iget-object v1, v0, Lcom/retq/solitairebot/vision/CardVision;->templates:Lcom/retq/solitairebot/vision/GlyphTemplates;
    :L00f3
    move-object/from16 v2, v23
    :L00f5
    move/from16 v3, v24
    :L00f7
    move/from16 v5, v26
    :L00f9
    move/from16 v6, v27
    :L00fb
    invoke-virtual/range {v1 .. v6}, Lcom/retq/solitairebot/vision/GlyphTemplates;->recognize(Landroid/graphics/Bitmap;IIII)Lkotlin/Pair;
    :L00fe
    move-result-object v1
    :L00ff
    move v5, v6
    :L0100
    if-nez v1, :L010c
    :L0102
    move/from16 v2, v24
    :L0104
    move/from16 v18, v11
    :L0106
    move-object/from16 v11, v23
    :L0108
    goto/16 :L0185
    :L010a
    move/from16 v5, v27
    :L010c
    move-object/from16 v16, v1
    :L010e
    if-eqz v14, :L0152
    :L0110
    invoke-virtual/range {v16 .. v16}, Lkotlin/Pair;->getSecond()Ljava/lang/Object;
    :L0113
    move-result-object v1
    :L0114
    check-cast v1, Ljava/lang/Number;
    :L0116
    invoke-virtual {v1}, Ljava/lang/Number;->floatValue()F
    :L0119
    move-result v1
    :L011a
    invoke-virtual {v14}, Lcom/retq/solitairebot/vision/CardPosition;->getConfidence()F
    :L011d
    move-result v2
    :L011e
    add-float/2addr v2, v11
    :L011f
    cmpl-float v1, v1, v2
    :L0121
    if-gtz v1, :L0152
    :L0123
    invoke-virtual/range {v16 .. v16}, Lkotlin/Pair;->getSecond()Ljava/lang/Object;
    :L0126
    move-result-object v1
    :L0127
    check-cast v1, Ljava/lang/Number;
    :L0129
    invoke-virtual {v1}, Ljava/lang/Number;->floatValue()F
    :L012c
    move-result v1
    :L012d
    invoke-virtual {v14}, Lcom/retq/solitairebot/vision/CardPosition;->getConfidence()F
    :L0130
    move-result v2
    :L0131
    sub-float/2addr v1, v2
    :L0132
    invoke-static {v1}, Ljava/lang/Math;->abs(F)F
    :L0135
    move-result v1
    :L0136
    cmpg-float v1, v1, v11
    :L0138
    if-gtz v1, :L014b
    :L013a
    invoke-static {v15}, Ljava/lang/Math;->abs(I)I
    :L013d
    move-result v1
    :L013e
    invoke-virtual {v14}, Lcom/retq/solitairebot/vision/CardPosition;->getY()I
    :L0141
    move-result v2
    :L0142
    sub-int v2, v2, v25
    :L0144
    invoke-static {v2}, Ljava/lang/Math;->abs(I)I
    :L0147
    move-result v2
    :L0148
    if-ge v1, v2, :L014b
    :L014a
    goto :L0152
    :L014b
    move/from16 v2, v24
    :L014d
    move/from16 v18, v11
    :L014f
    move-object/from16 v11, v23
    :L0151
    goto :L0177
    :L0152
    new-instance v1, Lcom/retq/solitairebot/vision/CardPosition;
    :L0154
    invoke-virtual/range {v16 .. v16}, Lkotlin/Pair;->getFirst()Ljava/lang/Object;
    :L0157
    move-result-object v2
    :L0158
    move-object v6, v2
    :L0159
    check-cast v6, Lcom/retq/solitairebot/core/Card;
    :L015b
    invoke-virtual/range {v16 .. v16}, Lkotlin/Pair;->getSecond()Ljava/lang/Object;
    :L015e
    move-result-object v2
    :L015f
    check-cast v2, Ljava/lang/Number;
    :L0161
    invoke-virtual {v2}, Ljava/lang/Number;->floatValue()F
    :L0164
    move-result v7
    :L0165
    move v8, v9
    if-lez v15, :overlap_position_height
    sub-int/2addr v8, v15
    :overlap_position_height
    invoke-static {v8, v5}, Lkotlin/ranges/RangesKt;->coerceAtMost(II)I
    :L0168
    move-result v8
    :L0169
    move/from16 v2, v24
    :L016b
    move v3, v4
    :L016c
    move/from16 v18, v11
    :L016e
    move-object/from16 v11, v23
    :L0170
    move/from16 v4, v26
    :L0172
    invoke-direct/range {v1 .. v8}, Lcom/retq/solitairebot/vision/CardPosition;-><init>(IIIILcom/retq/solitairebot/core/Card;FI)V
    :L0175
    move v4, v3
    :L0176
    move-object v14, v1
    :L0177
    iget-boolean v1, v0, Lcom/retq/solitairebot/vision/CardVision;->automaticMode:Z
    :L0179
    if-eqz v1, :L0185
    :L017b
    if-nez v15, :L0185
    :L017d
    goto :L0199
    :L017e
    move/from16 v2, v24
    :L0180
    move v4, v3
    :L0181
    move/from16 v18, v11
    :L0183
    move-object/from16 v11, v23
    :L0185
    move/from16 v4, v26
    :L0187
    move/from16 v11, v18
    :L0189
    goto/16 :L009d
    :L018b
    move/from16 v2, v24
    :L018d
    move/from16 v18, v11
    :L018f
    move-object/from16 v11, v23
    :L0191
    goto :L0199
    :L0192
    move/from16 v2, v24
    :L0194
    move/from16 v18, v11
    :L0196
    move-object/from16 v11, v23
    :L0198
    move-object v14, v1
    :L0199
    if-eqz v14, :L01fa
    :L019b
    move-object v1, v14
    :L019c
    iget-boolean v2, v0, Lcom/retq/solitairebot/vision/CardVision;->automaticMode:Z
    if-eqz v2, :overlap_remember
    int-to-float v2, v9
    int-to-float v3, v5
    const v6, 1056629064
    mul-float/2addr v3, v6
    cmpl-float v2, v2, v3
    if-gez v2, :overlap_remember
    return-object v1
    :overlap_remember
    iget-object v3, v0, Lcom/retq/solitairebot/vision/CardVision;->templates:Lcom/retq/solitairebot/vision/GlyphTemplates;
    :L019e
    new-instance v4, Lcom/retq/solitairebot/capture/PixelBox;
    :L01a0
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/CardPosition;->getX()I
    :L01a3
    move-result v6
    :L01a4
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/CardPosition;->getY()I
    :L01a7
    move-result v7
    :L01a8
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/CardPosition;->getX()I
    :L01ab
    move-result v8
    :L01ac
    add-int v8, v8, v26
    :L01ae
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/CardPosition;->getY()I
    :L01b1
    move-result v13
    :L01b2
    add-int/2addr v13, v5
    :L01b3
    invoke-direct {v4, v6, v7, v8, v13}, Lcom/retq/solitairebot/capture/PixelBox;-><init>(IIII)V
    :L01b6
    invoke-virtual {v3, v11, v4}, Lcom/retq/solitairebot/vision/GlyphTemplates;->regionSignature(Landroid/graphics/Bitmap;Lcom/retq/solitairebot/capture/PixelBox;)[B
    :L01b9
    move-result-object v3
    :L01ba
    if-eqz v3, :L01f6
    :L01bc
    const/4 v4, 0
    :L01bd
    int-to-float v6, v9
    :L01be
    int-to-float v7, v5
    :L01bf
    div-float/2addr v6, v7
    :L01c0
    const/high16 v7, 1065353216
    :L01c2
    invoke-static {v7, v6}, Ljava/lang/Math;->min(FF)F
    :L01c5
    move-result v6
    :L01c6
    iget-object v7, v0, Lcom/retq/solitairebot/vision/CardVision;->cardMemory:Ljava/util/Map;
    :L01c8
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/CardPosition;->getCard()Lcom/retq/solitairebot/core/Card;
    :L01cb
    move-result-object v8
    :L01cc
    invoke-interface {v7, v8}, Ljava/util/Map;->get(Ljava/lang/Object;)Ljava/lang/Object;
    :L01cf
    move-result-object v7
    :L01d0
    check-cast v7, Lcom/retq/solitairebot/vision/CardVision$RememberedCard;
    :L01d2
    if-eqz v7, :L01e0
    :L01d4
    invoke-virtual {v7}, Lcom/retq/solitairebot/vision/CardVision$RememberedCard;->getVisibleFraction()F
    :L01d7
    move-result v8
    :L01d8
    cmpl-float v8, v6, v8
    :L01da
    if-ltz v8, :L01dd
    :L01dc
    goto :L01e0
    :L01dd
    move-object/from16 v16, v1
    :L01df
    goto :L01f4
    :L01e0
    iget-object v8, v0, Lcom/retq/solitairebot/vision/CardVision;->cardMemory:Ljava/util/Map;
    :L01e2
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/CardPosition;->getCard()Lcom/retq/solitairebot/core/Card;
    :L01e5
    move-result-object v13
    :L01e6
    new-instance v15, Lcom/retq/solitairebot/vision/CardVision$RememberedCard;
    :L01e8
    move-object/from16 v16, v1
    :L01ea
    invoke-virtual/range {v16 .. v16}, Lcom/retq/solitairebot/vision/CardPosition;->getConfidence()F
    :L01ed
    move-result v1
    :L01ee
    invoke-direct {v15, v3, v6, v1}, Lcom/retq/solitairebot/vision/CardVision$RememberedCard;-><init>([BFF)V
    :L01f1
    invoke-interface {v8, v13, v15}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;
    :L01f4
    nop
    :L01f5
    goto :L01f8
    :L01f6
    move-object/from16 v16, v1
    :L01f8
    nop
    :L01f9
    return-object v16
    :L01fa
    iget-boolean v1, v0, Lcom/retq/solitairebot/vision/CardVision;->automaticMode:Z
    if-eqz v1, :overlap_legacy_memory
    int-to-float v1, v9
    int-to-float v3, v5
    const v4, 1056629064
    mul-float/2addr v3, v4
    cmpl-float v1, v1, v3
    if-ltz v1, :L033d
    :overlap_legacy_memory
    int-to-float v1, v9
    :L01fb
    int-to-float v3, v5
    :L01fc
    const v4, 1043878380
    :L01ff
    mul-float/2addr v3, v4
    :L0200
    cmpl-float v1, v1, v3
    :L0202
    if-ltz v1, :L033d
    :L0204
    int-to-float v1, v9
    :L0205
    int-to-float v3, v5
    :L0206
    const/high16 v4, 1061158912
    :L0208
    mul-float/2addr v3, v4
    :L0209
    cmpg-float v1, v1, v3
    :L020b
    if-gez v1, :L033d
    :L020d
    if-ltz v2, :L033d
    :L020f
    add-int v1, v2, v26
    :L0211
    invoke-virtual {v11}, Landroid/graphics/Bitmap;->getWidth()I
    :L0214
    move-result v3
    :L0215
    if-gt v1, v3, :L033d
    :L0217
    int-to-float v1, v9
    :L0218
    int-to-float v3, v5
    :L0219
    div-float v13, v1, v3
    :L021b
    new-instance v1, Ljava/util/LinkedHashMap;
    :L021d
    invoke-direct {v1}, Ljava/util/LinkedHashMap;-><init>()V
    :L0220
    move-object v15, v1
    :L0221
    check-cast v15, Ljava/util/Map;
    :L0223
    neg-int v1, v12
    :L0224
    if-gt v1, v12, :L02f9
    :L0226
    add-int v3, v25, v1
    :L0228
    if-ltz v3, :L02ea
    :L022a
    add-int v4, v3, v5
    :L022c
    invoke-virtual {v11}, Landroid/graphics/Bitmap;->getHeight()I
    :L022f
    move-result v6
    :L0230
    if-le v4, v6, :L0235
    :L0232
    move v0, v1
    :L0233
    goto/16 :L02eb
    :L0235
    iget-object v4, v0, Lcom/retq/solitairebot/vision/CardVision;->templates:Lcom/retq/solitairebot/vision/GlyphTemplates;
    :L0237
    new-instance v6, Lcom/retq/solitairebot/capture/PixelBox;
    :L0239
    add-int v7, v2, v26
    :L023b
    add-int v8, v3, v5
    :L023d
    invoke-direct {v6, v2, v3, v7, v8}, Lcom/retq/solitairebot/capture/PixelBox;-><init>(IIII)V
    :L0240
    invoke-virtual {v4, v11, v6}, Lcom/retq/solitairebot/vision/GlyphTemplates;->regionSignature(Landroid/graphics/Bitmap;Lcom/retq/solitairebot/capture/PixelBox;)[B
    :L0243
    move-result-object v4
    :L0244
    if-nez v4, :L0249
    :L0246
    move v0, v1
    :L0247
    goto/16 :L02eb
    :L0249
    iget-object v6, v0, Lcom/retq/solitairebot/vision/CardVision;->cardMemory:Ljava/util/Map;
    :L024b
    invoke-interface {v6}, Ljava/util/Map;->entrySet()Ljava/util/Set;
    :L024e
    move-result-object v6
    :L024f
    invoke-interface {v6}, Ljava/util/Set;->iterator()Ljava/util/Iterator;
    :L0252
    move-result-object v16
    :L0253
    invoke-interface/range {v16 .. v16}, Ljava/util/Iterator;->hasNext()Z
    :L0256
    move-result v6
    :L0257
    if-eqz v6, :L02e7
    :L0259
    invoke-interface/range {v16 .. v16}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    :L025c
    move-result-object v6
    :L025d
    check-cast v6, Ljava/util/Map$Entry;
    :L025f
    invoke-interface {v6}, Ljava/util/Map$Entry;->getKey()Ljava/lang/Object;
    :L0262
    move-result-object v7
    :L0263
    check-cast v7, Lcom/retq/solitairebot/core/Card;
    :L0265
    invoke-interface {v6}, Ljava/util/Map$Entry;->getValue()Ljava/lang/Object;
    :L0268
    move-result-object v6
    :L0269
    move-object/from16 v20, v6
    :L026b
    check-cast v20, Lcom/retq/solitairebot/vision/CardVision$RememberedCard;
    :L026d
    invoke-virtual/range {v20 .. v20}, Lcom/retq/solitairebot/vision/CardVision$RememberedCard;->getVisibleFraction()F
    :L0270
    move-result v6
    :L0271
    cmpg-float v6, v6, v13
    :L0273
    if-ltz v6, :L02da
    :L0275
    invoke-virtual/range {v20 .. v20}, Lcom/retq/solitairebot/vision/CardVision$RememberedCard;->getConfidence()F
    :L0278
    move-result v6
    :L0279
    iget-object v8, v0, Lcom/retq/solitairebot/vision/CardVision;->templates:Lcom/retq/solitairebot/vision/GlyphTemplates;
    :L027b
    invoke-virtual/range {v20 .. v20}, Lcom/retq/solitairebot/vision/CardVision$RememberedCard;->getSignature()[B
    :L027e
    move-result-object v0
    :L027f
    invoke-virtual {v8, v0, v4, v13}, Lcom/retq/solitairebot/vision/GlyphTemplates;->prefixSimilarity([B[BF)F
    :L0282
    move-result v0
    :L0283
    invoke-static {v6, v0}, Ljava/lang/Math;->min(FF)F
    :L0286
    move-result v0
    :L0287
    invoke-interface {v15, v7}, Ljava/util/Map;->get(Ljava/lang/Object;)Ljava/lang/Object;
    :L028a
    move-result-object v6
    :L028b
    move-object/from16 v21, v6
    :L028d
    check-cast v21, Lcom/retq/solitairebot/vision/CardPosition;
    :L028f
    if-eqz v21, :L02bd
    :L0291
    invoke-virtual/range {v21 .. v21}, Lcom/retq/solitairebot/vision/CardPosition;->getConfidence()F
    :L0294
    move-result v6
    :L0295
    add-float v6, v6, v18
    :L0297
    cmpl-float v6, v0, v6
    :L0299
    if-gtz v6, :L02bd
    :L029b
    invoke-virtual/range {v21 .. v21}, Lcom/retq/solitairebot/vision/CardPosition;->getConfidence()F
    :L029e
    move-result v6
    :L029f
    sub-float v6, v0, v6
    :L02a1
    invoke-static {v6}, Ljava/lang/Math;->abs(F)F
    :L02a4
    move-result v6
    :L02a5
    cmpg-float v6, v6, v18
    :L02a7
    if-gtz v6, :L02ba
    :L02a9
    invoke-static {v1}, Ljava/lang/Math;->abs(I)I
    :L02ac
    move-result v6
    :L02ad
    invoke-virtual/range {v21 .. v21}, Lcom/retq/solitairebot/vision/CardPosition;->getY()I
    :L02b0
    move-result v8
    :L02b1
    sub-int v8, v8, v25
    :L02b3
    invoke-static {v8}, Ljava/lang/Math;->abs(I)I
    :L02b6
    move-result v8
    :L02b7
    if-ge v6, v8, :L02ba
    :L02b9
    goto :L02bd
    :L02ba
    move-object/from16 v0, v22
    :L02bc
    goto :L0253
    :L02bd
    move v6, v1
    :L02be
    new-instance v1, Lcom/retq/solitairebot/vision/CardPosition;
    :L02c0
    move-object v8, v7
    :L02c1
    move v7, v0
    :L02c2
    move v0, v6
    :L02c3
    move-object v6, v8
    :L02c4
    move v8, v9
    :L02c5
    move-object v9, v4
    :L02c6
    move/from16 v4, v26
    :L02c8
    invoke-direct/range {v1 .. v8}, Lcom/retq/solitairebot/vision/CardPosition;-><init>(IIIILcom/retq/solitairebot/core/Card;FI)V
    :L02cb
    invoke-interface {v15, v6, v1}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;
    :L02ce
    move/from16 v2, v24
    :L02d0
    move/from16 v5, v27
    :L02d2
    move v1, v0
    :L02d3
    move-object v4, v9
    :L02d4
    move-object/from16 v0, v22
    :L02d6
    move/from16 v9, v28
    :L02d8
    goto/16 :L0253
    :L02da
    move v0, v1
    :L02db
    move-object v9, v4
    :L02dc
    move-object v6, v7
    :L02dd
    move/from16 v2, v24
    :L02df
    move/from16 v5, v27
    :L02e1
    move-object/from16 v0, v22
    :L02e3
    move/from16 v9, v28
    :L02e5
    goto/16 :L0253
    :L02e7
    move v0, v1
    :L02e8
    move-object v9, v4
    :L02e9
    goto :L02eb
    :L02ea
    move v0, v1
    :L02eb
    if-eq v0, v12, :L02f9
    :L02ed
    add-int/lit8 v1, v0, 1
    :L02ef
    move-object/from16 v0, v22
    :L02f1
    move/from16 v2, v24
    :L02f3
    move/from16 v5, v27
    :L02f5
    move/from16 v9, v28
    :L02f7
    goto/16 :L0226
    :L02f9
    invoke-interface {v15}, Ljava/util/Map;->values()Ljava/util/Collection;
    :L02fc
    move-result-object v0
    :L02fd
    check-cast v0, Ljava/lang/Iterable;
    :L02ff
    const/4 v1, 0
    :L0300
    new-instance v2, Lcom/retq/solitairebot/vision/CardVision$recognizeAt$$inlined$sortedByDescending$1;
    :L0302
    invoke-direct {v2}, Lcom/retq/solitairebot/vision/CardVision$recognizeAt$$inlined$sortedByDescending$1;-><init>()V
    :L0305
    check-cast v2, Ljava/util/Comparator;
    :L0307
    invoke-static {v0, v2}, Lkotlin/collections/CollectionsKt;->sortedWith(Ljava/lang/Iterable;Ljava/util/Comparator;)Ljava/util/List;
    :L030a
    move-result-object v0
    :L030b
    nop
    :L030c
    invoke-static {v0}, Lkotlin/collections/CollectionsKt;->firstOrNull(Ljava/util/List;)Ljava/lang/Object;
    :L030f
    move-result-object v1
    :L0310
    check-cast v1, Lcom/retq/solitairebot/vision/CardPosition;
    :L0312
    if-nez v1, :L0315
    :L0314
    return-object v19
    :L0315
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/CardPosition;->getConfidence()F
    :L0318
    move-result v2
    :L0319
    const v3, 1064682127
    :L031c
    cmpl-float v2, v2, v3
    :L031e
    if-ltz v2, :L033d
    :L0320
    invoke-virtual {v1}, Lcom/retq/solitairebot/vision/CardPosition;->getConfidence()F
    :L0323
    move-result v2
    :L0324
    move/from16 v3, v17
    :L0326
    invoke-static {v0, v3}, Lkotlin/collections/CollectionsKt;->getOrNull(Ljava/util/List;I)Ljava/lang/Object;
    :L0329
    move-result-object v3
    :L032a
    check-cast v3, Lcom/retq/solitairebot/vision/CardPosition;
    :L032c
    if-eqz v3, :L0333
    :L032e
    invoke-virtual {v3}, Lcom/retq/solitairebot/vision/CardPosition;->getConfidence()F
    :L0331
    move-result v3
    :L0332
    goto :L0334
    :L0333
    const/4 v3, 0
    :L0334
    sub-float/2addr v2, v3
    :L0335
    const v3, 1027101164
    :L0338
    cmpl-float v2, v2, v3
    :L033a
    if-ltz v2, :L033d
    :L033c
    return-object v1
    :L033d
    return-object v19
    :L033e
    move-object/from16 v11, v23
    :L0340
    const/16 v19, 0
    :L0342
    return-object v19
    :L0343
.end method
