import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import java.util.*;
import ghidra.program.model.mem.*;
public class S50Stats extends GhidraScript {
  public void run() throws Exception {
    Listing l=currentProgram.getListing();
    MemoryBlock[] bl=currentProgram.getMemory().getBlocks(); for(MemoryBlock b:bl) println("BLK "+b.getName()+" "+b.getStart()+"-"+b.getEnd());
    Address s=bl[bl.length-1].getStart(), e=bl[bl.length-1].getEnd();
    String sd=System.getenv("SEED"); if(sd!=null) s=toAddr(sd); boolean ok=disassemble(s); println("DIS "+ok+" "+getInstructionAt(s));
    analyzeAll(currentProgram);
    long ins=0; TreeMap<String,Integer> out=new TreeMap<>();
    InstructionIterator it=l.getInstructions(true);
    while(it.hasNext()){Instruction i=it.next();ins++;
      for(Reference r:i.getReferencesFrom()){ if(!r.getReferenceType().isFlow())continue;
        Address t=r.getToAddress(); if(t.compareTo(s)<0||t.compareTo(e)>0){
          String k=Long.toHexString(t.getOffset()>>12); if(false)println("OUT "+i.getAddress()+" "+i+" -> "+t); out.merge(k,1,Integer::sum);}}}
    int bad=currentProgram.getBookmarkManager().getBookmarkCount("Error");
    println("RESULT ins="+ins+" funcs="+l.getFunctions(true).hasNext()+" nfunc="+currentProgram.getFunctionManager().getFunctionCount()+" errors="+bad+" outflows="+out);
  }
}
