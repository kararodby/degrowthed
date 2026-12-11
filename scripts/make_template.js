// Builds the editable discussion guide template (Word) into site/downloads.
// GitHub runs this automatically. Edit the wording below to change the template.
const fs=require('fs');
const {Document,Packer,Paragraph,TextRun,Table,TableRow,TableCell,WidthType,ShadingType,BorderStyle,HeadingLevel,LevelFormat,AlignmentType}=require('docx');
const PLUM="2E1A3B", CREAM="FFF4E0", GRAY="8A7F90";
const W=9360, L=2300, R=W-L;
const border={style:BorderStyle.SINGLE,size:4,color:"CFC4D6"};
const borders={top:border,bottom:border,left:border,right:border};
function row(label,hint,tall){
  const hintParas=(Array.isArray(hint)?hint:[hint]).map(h=>new Paragraph({spacing:{after:40},children:(typeof h==='string'?[new TextRun({text:h,italics:true,color:GRAY,size:18})]:h)}));
  if(tall) for(let i=0;i<2;i++) hintParas.push(new Paragraph({children:[]}));
  return new TableRow({children:[
    new TableCell({borders,width:{size:L,type:WidthType.DXA},shading:{fill:CREAM,type:ShadingType.CLEAR,color:"auto"},margins:{top:100,bottom:100,left:120,right:120},children:[new Paragraph({children:[new TextRun({text:label,bold:true,color:PLUM,size:20})]})]}),
    new TableCell({borders,width:{size:R,type:WidthType.DXA},margins:{top:100,bottom:100,left:140,right:140},children:hintParas})]});
}
function table(rows){return new Table({width:{size:W,type:WidthType.DXA},columnWidths:[L,R],rows:rows.map(r=>row(...r))});}
const q=(b,t)=>[new TextRun({text:b,bold:true,color:"52475A",size:18}),new TextRun({text:t,italics:true,color:GRAY,size:18})];
const H=(t,lvl)=>new Paragraph({heading:lvl,children:[new TextRun(t)]});
const P=(t,opts={})=>new Paragraph({spacing:{after:160},children:[new TextRun({text:t,...opts})]});
const B=t=>new Paragraph({numbering:{reference:"b",level:0},children:[new TextRun(t)]});
const doc=new Document({
 styles:{default:{document:{run:{font:"Arial",size:21}}},
  paragraphStyles:[
   {id:"Title",name:"Title",basedOn:"Normal",run:{font:"Arial",size:40,bold:true,color:PLUM},paragraph:{spacing:{before:0,after:120}}},
   {id:"Heading1",name:"Heading 1",basedOn:"Normal",next:"Normal",quickFormat:true,run:{font:"Arial",size:28,bold:true,color:PLUM},paragraph:{spacing:{before:320,after:140},keepNext:true,outlineLevel:0}},
   {id:"Heading2",name:"Heading 2",basedOn:"Normal",next:"Normal",quickFormat:true,run:{font:"Arial",size:24,bold:true,color:"C42E21"},paragraph:{spacing:{before:240,after:100},keepNext:true,outlineLevel:1}}]},
 numbering:{config:[{reference:"b",levels:[{level:0,format:LevelFormat.BULLET,text:"•",alignment:AlignmentType.LEFT,style:{paragraph:{indent:{left:720,hanging:360}}}}]}]},
 sections:[{properties:{page:{size:{width:12240,height:15840},margin:{top:1440,right:1440,bottom:1440,left:1440}}},children:[
  new Paragraph({heading:HeadingLevel.TITLE,children:[new TextRun("DegrowthEd Discussion Guide Template")]}),
  P("Use this template to turn any book, article, or film into a discussion guide that another group could pick up and run, even if no one in it knows much about degrowth yet. A good guide does the expert’s job: it explains what the text says, flags where conversations might get stuck, and points toward action."),
  P("Replace the gray italic prompts with your own text. Copy the Part 2 table once for each session. When you finish, share your guide with DegrowthEd staff so it can be added to the handbook’s content list for other chapters.",{color:"52475A"}),
  H("Part 1: About the text",HeadingLevel.HEADING_1),
  table([["Title, author, year",""],["Format and length",""],["Degrowth or aligned?","Degrowth (about degrowth directly) or aligned (a related cause or idea)"],
   ["Topic keywords","Choose from: Degrowth basics; Growth and economics; Ecological limits; Climate; Social justice; Global justice; Work and care; Commons and community; Indigenous knowledge; Technology; Policy; Movements and organizing"],
   ["Why read it","Two or three sentences: what the text argues and where it fits in degrowth thinking",true],
   ["Key concepts","Up to five terms, each with a plain-language definition",true],
   ["Suggested sessions","Which pages or chapters each session covers (about 40–60 pages per session)"],
   ["Access","Free, library, or low-cost copies; shorter excerpts if the full text is a lot"],
   ["Content notes","Anything participants may want to know in advance"]]),
  H("Part 2: Session plan",HeadingLevel.HEADING_1),
  P("Copy this table for each session.",{italics:true,color:GRAY}),
  H("Session 1",HeadingLevel.HEADING_2),
  table([["Reading","Chapters or pages"],["In brief","A short summary of the reading, so people who didn’t finish can still join in",true],
   ["Key passages","Two or three passages, with page numbers, to read aloud",true],
   ["Questions",["Five to seven in total, across four kinds:",q("Understanding: ","What is the author arguing?"),q("Connection: ","Where do we see this on campus or in our lives?"),q("Critique: ","Where might a skeptic push back? Do we agree?"),q("Action: ","What could this mean for our chapter?")],true],
   ["Likely sticking points","Objections or confusions that may come up, a short way to frame them, and where to learn more"],
   ["Facilitator notes","Where debate may get heated, timing tips, anything else"]]),
  H("Part 3: From discussion to action",HeadingLevel.HEADING_1),
  table([["Connections","Campus issues or allied groups this text relates to (see Appendix A of the handbook)"],["One next step","A concrete idea for what the group could do next"]]),
  H("Facilitation basics",HeadingLevel.HEADING_1),
  B("Share roles: a facilitator, a timekeeper, and a note-taker"),
  B("Rotate the facilitator each session, so everyone builds the skill"),
  B("Agree on ground rules, and open with a quick check-in"),
  B("Invite quieter voices in, and gently redirect anyone dominating"),
  B("Disagreement is welcome; remember integrity over purism"),
  B("Close with one takeaway from each person"),
 ]}]});
Packer.toBuffer(doc).then(b=>{const out=require('path').join(__dirname,'..','site','downloads','DegrowthEd-Discussion-Guide-Template.docx');fs.mkdirSync(require('path').dirname(out),{recursive:true});fs.writeFileSync(out,b);console.log('Built',out);});
