.method private final declared-synchronized reportCurrent(Ljava/lang/String;)Ljava/lang/String;
    .registers 22
    :L0000
    move-object/from16 v0, v21
    :L0002
    monitor-enter v20
    :L0003
    const-string v1, "extra"
    :L0005
    invoke-static {v0, v1}, Lkotlin/jvm/internal/Intrinsics;->checkNotNullParameter(Ljava/lang/Object;Ljava/lang/String;)V
    :L0008
    new-instance v1, Ljava/lang/StringBuilder;
    :L000a
    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V
    :L000d
    move-object v2, v1
    :L000e
    const/4 v3, 0
    :L000f
    const-string v4, "Solitaire AI Bot - 0.8.11 integrated candidate round diagnostics"
    :L0011
    invoke-virtual {v2, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L0014
    move-result-object v4
    :L0015
    const/16 v5, 10
    :L0017
    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;
    :L001a
    sget-object v4, Lcom/retq/solitairebot/control/RoundDiagnostics;->round:Ljava/lang/String;
    :L001c
    new-instance v6, Ljava/lang/StringBuilder;
    :L001e
    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V
    :L0021
    const-string v7, "Round ID: "
    :L0023
    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L0026
    move-result-object v6
    :L0027
    invoke-virtual {v6, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L002a
    move-result-object v4
    :L002b
    invoke-virtual {v4}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    :L002e
    move-result-object v4
    :L002f
    invoke-virtual {v2, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L0032
    move-result-object v4
    :L0033
    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;
    :L0036
    const-string v4, "Device screenshots and account identifiers are not included."
    :L0038
    invoke-virtual {v2, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L003b
    move-result-object v4
    :L003c
    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;
    :L003f
    sget-object v4, Lcom/retq/solitairebot/control/RoundDiagnostics;->counts:Ljava/util/LinkedHashMap;
    :L0041
    invoke-virtual {v4}, Ljava/util/LinkedHashMap;->entrySet()Ljava/util/Set;
    :L0044
    move-result-object v4
    :L0045
    const-string v6, "<get-entries>(...)"
    :L0047
    invoke-static {v4, v6}, Lkotlin/jvm/internal/Intrinsics;->checkNotNullExpressionValue(Ljava/lang/Object;Ljava/lang/String;)V
    :L004a
    move-object v7, v4
    :L004b
    check-cast v7, Ljava/lang/Iterable;
    :L004d
    new-instance v13, Lcom/retq/solitairebot/control/RoundDiagnostics$$ExternalSyntheticLambda0;
    :L004f
    invoke-direct {v13}, Lcom/retq/solitairebot/control/RoundDiagnostics$$ExternalSyntheticLambda0;-><init>()V
    :L0052
    const/16 v14, 31
    :L0054
    const/4 v15, 0
    :L0055
    const/4 v8, 0
    :L0056
    const/4 v9, 0
    :L0057
    const/4 v10, 0
    :L0058
    const/4 v11, 0
    :L0059
    const/4 v12, 0
    :L005a
    invoke-static/range {v7 .. v15}, Lkotlin/collections/CollectionsKt;->joinToString$default(Ljava/lang/Iterable;Ljava/lang/CharSequence;Ljava/lang/CharSequence;Ljava/lang/CharSequence;ILjava/lang/CharSequence;Lkotlin/jvm/functions/Function1;ILjava/lang/Object;)Ljava/lang/String;
    :L005d
    move-result-object v4
    :L005e
    new-instance v6, Ljava/lang/StringBuilder;
    :L0060
    invoke-direct {v6}, Ljava/lang/StringBuilder;-><init>()V
    :L0063
    const-string v7, "Whole-round events: "
    :L0065
    invoke-virtual {v6, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L0068
    move-result-object v6
    :L0069
    invoke-virtual {v6, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L006c
    move-result-object v4
    :L006d
    invoke-virtual {v4}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    :L0070
    move-result-object v4
    :L0071
    invoke-virtual {v2, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L0074
    move-result-object v4
    :L0075
    invoke-virtual {v4, v5}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;
    :L0078
    sget-object v4, Lcom/retq/solitairebot/control/RoundDiagnostics;->timings:Ljava/util/LinkedHashMap;
    :L007a
    check-cast v4, Ljava/util/Map;
    :L007c
    const/4 v6, 0
    :L007d
    invoke-interface {v4}, Ljava/util/Map;->entrySet()Ljava/util/Set;
    :L0080
    move-result-object v7
    :L0081
    invoke-interface {v7}, Ljava/util/Set;->iterator()Ljava/util/Iterator;
    :L0084
    move-result-object v7
    :L0085
    invoke-interface {v7}, Ljava/util/Iterator;->hasNext()Z
    :L0088
    move-result v8
    :L0089
    if-eqz v8, :L010f
    :L008b
    invoke-interface {v7}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    :L008e
    move-result-object v8
    :L008f
    check-cast v8, Ljava/util/Map$Entry;
    :L0091
    const/4 v9, 0
    :L0092
    invoke-interface {v8}, Ljava/util/Map$Entry;->getKey()Ljava/lang/Object;
    :L0095
    move-result-object v10
    :L0096
    check-cast v10, Ljava/lang/String;
    :L0098
    invoke-interface {v8}, Ljava/util/Map$Entry;->getValue()Ljava/lang/Object;
    :L009b
    move-result-object v11
    :L009c
    check-cast v11, Lcom/retq/solitairebot/control/RoundDiagnostics$Timing;
    :L009e
    invoke-virtual {v11}, Lcom/retq/solitairebot/control/RoundDiagnostics$Timing;->getCount()I
    :L00a1
    move-result v12
    :L00a2
    invoke-virtual {v11}, Lcom/retq/solitairebot/control/RoundDiagnostics$Timing;->getTotal()J
    :L00a5
    move-result-wide v13
    :L00a6
    invoke-virtual {v11}, Lcom/retq/solitairebot/control/RoundDiagnostics$Timing;->getCount()I
    :L00a9
    move-result v15
    :L00aa
    move/from16 v16, v6
    :L00ac
    int-to-long v5, v15
    :L00ad
    div-long/2addr v13, v5
    :L00ae
    invoke-virtual {v11}, Lcom/retq/solitairebot/control/RoundDiagnostics$Timing;->getMinimum()J
    :L00b1
    move-result-wide v5
    :L00b2
    move v15, v3
    :L00b3
    move-object/from16 v17, v4
    :L00b5
    invoke-virtual {v11}, Lcom/retq/solitairebot/control/RoundDiagnostics$Timing;->getMaximum()J
    :L00b8
    move-result-wide v3
    :L00b9
    move-object/from16 v18, v1
    :L00bb
    new-instance v1, Ljava/lang/StringBuilder;
    :L00bd
    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V
    :L00c0
    invoke-virtual {v1, v10}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L00c3
    move-result-object v1
    :L00c4
    move-object/from16 v19, v7
    :L00c6
    const-string v7, ": n="
    :L00c8
    invoke-virtual {v1, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L00cb
    move-result-object v1
    :L00cc
    invoke-virtual {v1, v12}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    :L00cf
    move-result-object v1
    :L00d0
    const-string v7, ", mean="
    :L00d2
    invoke-virtual {v1, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L00d5
    move-result-object v1
    :L00d6
    invoke-virtual {v1, v13, v14}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;
    :L00d9
    move-result-object v1
    :L00da
    const-string v7, "ms, min="
    :L00dc
    invoke-virtual {v1, v7}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L00df
    move-result-object v1
    :L00e0
    invoke-virtual {v1, v5, v6}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;
    :L00e3
    move-result-object v1
    :L00e4
    const-string v5, "ms, max="
    :L00e6
    invoke-virtual {v1, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L00e9
    move-result-object v1
    :L00ea
    invoke-virtual {v1, v3, v4}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;
    :L00ed
    move-result-object v1
    :L00ee
    const-string v3, "ms"
    :L00f0
    invoke-virtual {v1, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L00f3
    move-result-object v1
    :L00f4
    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    :L00f7
    move-result-object v1
    :L00f8
    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L00fb
    move-result-object v1
    :L00fc
    const/16 v3, 10
    :L00fe
    invoke-virtual {v1, v3}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;
    :L0101
    nop
    :L0102
    move v3, v15
    :L0103
    move/from16 v6, v16
    :L0105
    move-object/from16 v4, v17
    :L0107
    move-object/from16 v1, v18
    :L0109
    move-object/from16 v7, v19
    :L010b
    const/16 v5, 10
    :L010d
    goto/16 :L0085
    :L010f
    move-object/from16 v18, v1
    :L0111
    move v15, v3
    :L0112
    move-object/from16 v17, v4
    :L0114
    move/from16 v16, v6
    :L0116
    move-object v1, v0
    :L0117
    check-cast v1, Ljava/lang/CharSequence;
    :L0119
    invoke-interface {v1}, Ljava/lang/CharSequence;->length()I
    :L011c
    move-result v1
    :L011d
    if-lez v1, :L0121
    :L011f
    const/4 v1, 1
    :L0120
    goto :L0122
    :L0121
    const/4 v1, 0
    :L0122
    if-eqz v1, :L0133
    :L0124
    const/16 v1, 8192
    :L0126
    invoke-static {v0, v1}, Lkotlin/text/StringsKt;->take(Ljava/lang/String;I)Ljava/lang/String;
    :L0129
    move-result-object v1
    :L012a
    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L012d
    move-result-object v1
    :L012e
    const/16 v3, 10
    :L0130
    invoke-virtual {v1, v3}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;
    :L0133
    sget-object v1, Lcom/retq/solitairebot/control/RoundDiagnostics;->items:Ljava/util/ArrayDeque;
    :L0135
    invoke-virtual {v1}, Ljava/util/ArrayDeque;->size()I
    :L0138
    move-result v1
    :L0139
    new-instance v3, Ljava/lang/StringBuilder;
    :L013b
    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V
    :L013e
    const-string v4, "Events ("
    :L0140
    invoke-virtual {v3, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L0143
    move-result-object v3
    :L0144
    invoke-virtual {v3, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    :L0147
    move-result-object v1
    :L0148
    const-string v3, " most recent):"
    :L014a
    invoke-virtual {v1, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L014d
    move-result-object v1
    :L014e
    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    :L0151
    move-result-object v1
    :L0152
    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L0155
    move-result-object v1
    :L0156
    const/16 v3, 10
    :L0158
    invoke-virtual {v1, v3}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;
    :L015b
    sget-object v1, Lcom/retq/solitairebot/control/RoundDiagnostics;->items:Ljava/util/ArrayDeque;
    :L015d
    check-cast v1, Ljava/lang/Iterable;
    :L015f
    const/4 v3, 0
    :L0160
    invoke-interface {v1}, Ljava/lang/Iterable;->iterator()Ljava/util/Iterator;
    :L0163
    move-result-object v4
    :L0164
    invoke-interface {v4}, Ljava/util/Iterator;->hasNext()Z
    :L0167
    move-result v5
    :L0168
    if-eqz v5, :L017d
    :L016a
    invoke-interface {v4}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    :L016d
    move-result-object v5
    :L016e
    move-object v6, v5
    :L016f
    check-cast v6, Ljava/lang/String;
    :L0171
    const/4 v7, 0
    :L0172
    invoke-virtual {v2, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :L0175
    move-result-object v8
    :L0176
    const/16 v9, 10
    :L0178
    invoke-virtual {v8, v9}, Ljava/lang/StringBuilder;->append(C)Ljava/lang/StringBuilder;
    :L017b
    nop
    :L017c
    goto :L0164
    :L017d
    nop
    :L017e
    nop
    :L017f
    invoke-virtual/range {v18 .. v18}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    :L0182
    move-result-object v1
    :L0183
    monitor-exit v20
    :L0184
    return-object v1
    :L0185
    move-exception v0
    :L0186
    monitor-exit v20
    :L0187
    throw v0
    :L0188
    .catchall {:L0003 .. :L0183} :L0185
    .catchall {:L0186 .. :L0187} :L0185
.end method
