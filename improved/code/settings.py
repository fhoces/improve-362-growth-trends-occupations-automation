"""Every choice the paper leaves open, as one named switch, with its place in the paper.

Paper: Handel, "Growth trends for selected occupations considered at risk from automation",
Monthly Labor Review, July 2022. Main number: Table 3, panel A subtotal, percent change 1999-2009.
"""

# Input files, relative to the inputs folder given on the command line.
ARTICLE = "article/mlr-2022-handel.html"          # the article page; Table 2 holds the codes and panels
OEWS = {                                            # OEWS national cross-industry estimates (bls.gov/oes/tables.htm)
    1999: "oews/oes99nat.zip",                      # 1999 national
    2009: "oews/oesm09nat.zip",                     # May 2009 national
}
XWALK_2010_2018 = "crosswalk/soc_2010_to_2018_crosswalk.xlsx"   # BLS, November 2017
XWALK_2000_2010 = "crosswalk/onet_2009_to_2010_crosswalk.csv"   # O*NET-SOC 2009 (SOC 2000 based) to 2010

# Caption that identifies Table 2 on the page.
TABLE2_CAPTION = "Table 2. Job trends for detailed occupations considered high risk"

# Which SOC 2010 codes a printed code stands for. A note to Table 2 says, in our words, that the printed codes are
# SOC 2010 codes and that the SOC 2000 and SOC 2018 codes may differ. Not stated how they were matched.
#   "soc2018_group": every SOC 2010 code that maps into the same SOC 2018 code(s) as the printed code
#                    (the titles printed are SOC 2018 titles, e.g. "Fast food and counter workers").
#   "printed_code_only": the printed code alone.
SOC_GROUP_RULE = "soc2018_group"

# "All occupations" row (Table 2 and 3, code 00-0000).
#   "total_row": the 00-0000 row of each OEWS file.
#   "sum_detailed_common": the sum of detailed occupations present in both years (text: occupations
#                          "that can be followed consistently").
#   "total_row_or_major_sum": the 00-0000 row where printed, else the sum of the major-group rows (the 1999 file has no
#                          00-0000 row; added by the census project after the second stop on the real files, before any result).
ALL_OCC = "total_row_or_major_sum"

# Percent change on the subtotal (growth of the sum).
PANELS = ["A", "B"]

# A row whose detailed codes are missing in one year's file while that file prints their broad row (six digits ending in 0)
# and no detailed code of that group (1999: 27-3020 for 27-3021 and 27-3022). Added by the census project after the first run on the real
# files stopped there, before any result was seen. True: the broad row stands for them. False: stop.
BROAD_FALLBACK = True
