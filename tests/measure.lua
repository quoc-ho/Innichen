-- Record the positions selected by LuaTeX after math layout, in scaled points.
local file = assert(io.open(outfile, "w"))
local function scan(box, x, y, out)
  local vertical = box.id==node.id("vlist")
  if vertical then y=y+box.height end
  for n in node.traverse(box.list) do
    local t = node.type(n.id)
    if t=="glyph" then
      local f=font.getfont(n.font)
      assert(f.psname=="IntreccioMath-Regular", f.psname)
      local c=assert(f.characters[n.char])
      out[#out+1]=string.format("%d,%d,%.0f,%.0f",assert(c.index),f.size,x+n.xoffset,y+n.yoffset)
      x=x+n.width
    elseif t=="hlist" or t=="vlist" then
      if vertical then
        y=y-n.height
        scan(n,x+n.shift,y,out)
        y=y-n.depth
      else
        scan(n,x,y-n.shift,out)
        x=x+n.width
      end
    elseif t=="kern" or t=="glue" or t=="rule" then
      local v
      if t=="kern" then v=n.kern
      elseif t=="glue" then v=node.effective_glue(n,box)
      elseif vertical then v=n.height+n.depth
      else v=n.width end
      if vertical then y=y-v else x=x+v end
    elseif t=="math" then x=x+n.surround
    elseif t~="penalty" and t~="dir" and t~="whatsit" then error(t) end
  end
end
function measure(id)
  local a=tex.box[0]
  local s={id,a.width}
  scan(a,0,0,s)
  assert(#s>=4)
  file:write(table.concat(s,","),"\n")
end
function done() file:close() end
