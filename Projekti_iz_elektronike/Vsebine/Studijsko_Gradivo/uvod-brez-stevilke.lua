-- Uvod (prvi naslov 1. ravni "UVOD") naj v knjigi nima številke poglavja.
local done = false
function Header(h)
  if not done and h.level == 1 and pandoc.utils.stringify(h.content) == "UVOD" then
    done = true
    h.classes:insert("unnumbered")
    return h
  end
end
