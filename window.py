"""lessons in the window: one row says that what others will read has changed."""
draws("told")(lambda below, s: (vars(s).update(sign="done"), show("note", s))[1] if s.text[:9] == "Learned: " else below())
