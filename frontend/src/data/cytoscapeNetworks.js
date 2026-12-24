function network(sourcePackage, fileName, caption) {
  return {
    sourcePackage,
    fileName,
    imageUrl: `${import.meta.env.BASE_URL}cytoscape-networks/${encodeURIComponent(fileName)}`,
    caption,
    attribution:
      "Source: archived Cytoscape network image; package-to-record mapping follows the audited importer provenance.",
  };
}

export const cytoscapeNetworksByTfId = {
  2: [
    network("TaZNF", "TaZNF.png", "TaZNF source package for TF record #2."),
  ],
  3: [
    network(
      "AtDOF5.8",
      "AtDOF5.8.png",
      "AtDOF5.8 source package for TF record #3.",
    ),
  ],
  9: [
    network(
      "BnCDF1",
      "BnCDF1 similar protein.png",
      "BnCDF1 source package for TF record #9; the original asset is labelled “similar protein.”",
    ),
  ],
  12: [
    network(
      "OsDOF1",
      "OsDOF1 similar protein.png",
      "OsDOF1 source package for TF record #12; the original asset is labelled “similar protein.”",
    ),
  ],
  15: [
    network("OsDOF18", "OsDOF18.png", "OsDOF18 source package for TF record #15."),
  ],
  16: [
    network("SlMBP11", "SlMBP11.png", "SlMBP11 source package for TF record #16."),
  ],
  17: [
    network("SlMBP8", "SlMBP8.png", "SlMBP8 source package for TF record #17."),
  ],
  19: [
    network(
      "TaMADS51",
      "TaMADS51 similar protein.png",
      "TaMADS51 source package for TF record #19; the original asset is labelled “similar protein.”",
    ),
  ],
  20: [
    network("OsMADS3", "OsMADS3.png", "OsMADS3 source package for TF record #20."),
  ],
  21: [
    network(
      "OsMADS25",
      "OsMADS25.png",
      "OsMADS25 source package shared by TF records #21 and #22.",
    ),
  ],
  22: [
    network(
      "OsMADS25",
      "OsMADS25.png",
      "OsMADS25 source package shared by TF records #21 and #22.",
    ),
  ],
  23: [
    network("TDR6", "TDR6.png", "TDR6 source package for TF record #23."),
  ],
  28: [
    network(
      "OsNLP1",
      "NLP1.png",
      "OsNLP1 source package mapped to TF record #28 (NLP family).",
    ),
    network(
      "OsNLP2",
      "NLP2.png",
      "OsNLP2 source package mapped to TF records #28 (NLP family) and #37 (NLP2).",
    ),
    network(
      "OsNLP3",
      "NLP3.png",
      "OsNLP3 source package mapped to TF record #28 (NLP family).",
    ),
  ],
  29: [
    network(
      "NLP7",
      "NLP7.png",
      "NLP7 source package shared by TF records #29, #30, #34, and #35.",
    ),
  ],
  30: [
    network(
      "NLP7",
      "NLP7.png",
      "NLP7 source package shared by TF records #29, #30, #34, and #35.",
    ),
  ],
  31: [
    network("MtNLP1", "MtNLP1.png", "MtNLP1 source package for TF record #31."),
  ],
  33: [
    network(
      "SLNLP1",
      "SlNLP1.png",
      "SLNLP1 source package mapped to TF record #33 (NLP1 / NLP5).",
    ),
    network(
      "SlNLP5",
      "SlNLP5.png",
      "SlNLP5 source package mapped to TF record #33 (NLP1 / NLP5).",
    ),
  ],
  34: [
    network(
      "NLP7",
      "NLP7.png",
      "NLP7 source package shared by TF records #29, #30, #34, and #35.",
    ),
  ],
  35: [
    network(
      "NLP7",
      "NLP7.png",
      "NLP7 source package shared by TF records #29, #30, #34, and #35.",
    ),
  ],
  37: [
    network(
      "OsNLP2",
      "NLP2.png",
      "OsNLP2 source package mapped to TF records #28 (NLP family) and #37 (NLP2).",
    ),
  ],
  38: [
    network("OsNLP4", "OsNLP4.png", "OsNLP4 source package for TF record #38."),
  ],
  39: [
    network("NLP8", "AtNLP8.png", "NLP8 source package for TF record #39."),
  ],
  43: [
    network("CAMTA3", "CAMTA3.png", "CAMTA3 source package for TF record #43."),
  ],
  44: [
    network(
      "VOZ1",
      "VOZ1.png",
      "VOZ1 source package mapped to TF record #44 (VOZ1 / VOZ2).",
    ),
    network(
      "VOZ2",
      "VOZ2.png",
      "VOZ2 source package mapped to TF record #44 (VOZ1 / VOZ2).",
    ),
  ],
  45: [
    network("EIN3", "EIN3.png", "EIN3 source package for TF record #45."),
  ],
  51: [
    network("OsADR3", "OsADR3.png", "OsADR3 source package for TF record #51."),
  ],
  54: [
    network(
      "AtPLATZ2",
      "AtPLATZ2.png",
      "AtPLATZ2 source package for TF record #54.",
    ),
  ],
  55: [
    network(
      "AtPLATZ4",
      "AtPLATZ4.png",
      "AtPLATZ4 source package for TF record #55.",
    ),
  ],
  58: [
    network(
      "ZmBES1-BZR1",
      "BZR1.png",
      "ZmBES1-BZR1 source package for TF record #58 (maize); not the tomato SlBZR1 package.",
    ),
  ],
  60: [
    network("AHL10", "AHL10.png", "AHL10 source package for TF record #60."),
  ],
  61: [
    network("C3H47", "OsC3H47.png", "C3H47 source package for TF record #61."),
  ],
  62: [
    network(
      "AtC3H15",
      "AtC3H15.png",
      "AtC3H15 source package for TF record #62.",
    ),
  ],
  63: [
    network(
      "AtC3H14",
      "AtC3H14.png",
      "AtC3H14 source package for TF record #63.",
    ),
  ],
};
