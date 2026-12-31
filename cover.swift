import AppKit
let image=NSImage(size:NSSize(width:1200,height:630))
image.lockFocus()
func rgb(_ r:CGFloat,_ g:CGFloat,_ b:CGFloat)->NSColor{NSColor(calibratedRed:r,green:g,blue:b,alpha:1)}
func rect(_ x:CGFloat,_ y:CGFloat,_ w:CGFloat,_ h:CGFloat,_ c:NSColor){c.setFill();NSBezierPath(rect:NSRect(x:x,y:y,width:w,height:h)).fill()}
func label(_ text:String,_ x:CGFloat,_ y:CGFloat,_ size:CGFloat,_ c:NSColor,_ serif:Bool=false){(text as NSString).draw(at:NSPoint(x:x,y:y),withAttributes:[.font:serif ? NSFont(name:"Georgia-Bold",size:size)! : NSFont.boldSystemFont(ofSize:size),.foregroundColor:c])}
let cream=rgb(0.99,0.96,0.88),ink=rgb(0.12,0.23,0.19),wine=rgb(0.47,0.14,0.22),teal=rgb(0.30,0.52,0.43),gray=rgb(0.78,0.76,0.68)
rect(0,0,1200,630,cream);rect(0,620,1200,10,wine)
label("CRICKETDREAM RESEARCH  /  IPL 2008–26",64,564,25,wine)
label("Virat Kohli’s IPL evolution",64,475,52,ink,true)
label("2026: powerplay vs middle-over strike rates",64,418,34,ink,true)
rect(64,126,1072,258,rgb(0.93,0.90,0.81))
label("OVERS 1–6",90,339,24,wine);label("OVERS 7–15",630,339,24,wine)
func bar(_ x:CGFloat,_ y:CGFloat,_ title:String,_ value:CGFloat,_ color:NSColor){label(title,x,y+22,22,ink);rect(x,y,390,16,gray);rect(x,y,value/200*390,16,color);label(String(format:"%.1f",Double(value)),x+401,y-3,27,ink,true)}
bar(90,275,"Kohli",174.8,wine);bar(90,205,"Peer rate",167.8,teal)
bar(630,275,"Kohli",143.1,wine);bar(630,205,"Peer rate",170.7,teal)
label("9,336 CAREER RUNS  •  19 SEASONS  •  ORIGINAL ANALYSIS",64,77,26,ink)
label("cricketdream.in/research",64,29,24,wine)
label("Presented by Celebrasa.com",785,29,22,wine)
image.unlockFocus()
let bitmap=NSBitmapImageRep(data:image.tiffRepresentation!)!
try bitmap.representation(using:.jpeg,properties:[.compressionFactor:0.93])!.write(to:URL(fileURLWithPath:CommandLine.arguments[1]))
