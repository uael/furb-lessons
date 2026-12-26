"""lessons in the window: one row says that what others will read has changed."""
draws("told")(lambda below, s: show("note", s) if s.text[:9] == "Learned: " else below())
