import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
public class Dump extends GhidraScript { public void run() throws Exception {
  disassemble(toAddr(0x4000)); String sd=System.getenv("SEEDS"); if(sd!=null) for(String x:sd.split(",")) disassemble(toAddr(Long.decode(x))); analyzeAll(currentProgram);
  StringBuilder sb=new StringBuilder();
  InstructionIterator it=currentProgram.getListing().getInstructions(true);
  while(it.hasNext()){Instruction i=it.next(); sb.append(i.getAddress()+"  "+i+"\n");}
  java.nio.file.Files.writeString(java.nio.file.Path.of(System.getenv("OUTF")),sb.toString());
}}
