import re
import json
import uuid
from pathlib import Path

# Mapping of canonical titles for key/common sections in BNS and BNSS
# For sections not explicitly mapped, heuristic extraction from section text is used.
BNS_TITLES = {
    1: "Short title, extent and commencement",
    2: "Definitions",
    3: "General explanations",
    4: "Punishments",
    5: "Commutation of sentence",
    6: "Fractions of terms of punishment",
    7: "Sentence may be (in certain cases of imprisonment) wholly or partly rigorous or simple",
    8: "Amount of fine, liability in default of payment of fine, etc.",
    9: "Limit of punishment of offence made up of several offences",
    10: "Punishment of person guilty of one of several offences, the judgment stating that it is doubtful of which",
    11: "Solitary confinement",
    12: "Limit of solitary confinement",
    13: "Enhanced punishment for certain offences after previous conviction",
    14: "Act done by a person bound, or by mistake of fact believing himself bound, by law",
    15: "Act of Judge when acting judicially",
    16: "Act done pursuant to the judgment or order of Court",
    17: "Act done by a person justified, or by mistake of fact believing himself justified, by law",
    18: "Accident in doing a lawful act",
    19: "Act likely to cause harm, but done without criminal intent, and to prevent other harm",
    20: "Act of child under seven years of age",
    21: "Act of child above seven and under twelve of immature understanding",
    22: "Act of a person of unsound mind",
    23: "Act of a person incapable of judgment by reason of intoxication caused against his will",
    24: "Offence requiring a particular intent or knowledge committed by one who is intoxicated",
    25: "Act not intended and not known to be likely to cause death or grievous hurt, done by consent",
    26: "Act not intended to cause death, done by consent in good faith for person's benefit",
    27: "Act done in good faith for benefit of child or person of unsound mind, by or by consent of guardian",
    28: "Consent known to be given under fear or misconception",
    29: "Acts which are offences independently of harm caused",
    30: "Act done in good faith for benefit of a person without consent",
    31: "Communication made in good faith",
    32: "Act to which a person is compelled by threats",
    33: "Act causing slight harm",
    34: "Things done in private defence",
    35: "Right of private defence of the body and of property",
    36: "Right of private defence against act of a person of unsound mind, etc.",
    37: "Acts against which there is no right of private defence",
    38: "When the right of private defence of the body extends to causing death",
    39: "When such right extends to causing any harm other than death",
    40: "Commencement and continuance of the right of private defence of the body",
    41: "When the right of private defence of property extends to causing death",
    42: "When such right extends to causing any harm other than death",
    43: "Commencement and continuance of the right of private defence of property",
    44: "Right of private defence against deadly assault when there is risk of harm to innocent person",
    45: "Abetment of a thing",
    46: "Abettor",
    47: "Abetment in India of offences outside India",
    48: "Punishment of abetment if the act abetted is committed in consequence and where no express provision is made for its punishment",
    49: "Punishment of abetment if person abetted does act with different intention from that of abettor",
    50: "Liability of abettor when one act abetted and different act done",
    51: "Abettor when liable to cumulative punishment for act abetted and for act done",
    52: "Liability of abettor for an effect caused by the act abetted different from that intended by the abettor",
    53: "Abetment when liable to punishment if offence not committed",
    54: "Abetting commission of offence by the public or by more than ten persons",
    61: "Criminal conspiracy",
    62: "Punishment of criminal conspiracy",
    63: "Rape",
    64: "Punishment for rape",
    65: "Punishment for rape in certain cases",
    66: "Punishment for causing death or resulting in persistent vegetative state of victim",
    67: "Sexual intercourse by husband upon his wife during separation",
    68: "Sexual intercourse by a person in authority",
    69: "Sexual intercourse by employing deceitful means, etc.",
    70: "Gang rape",
    71: "Punishment for repeat offenders",
    72: "Disclosure of identity of victim of certain offences, etc.",
    73: "Assault or criminal force to woman with intent to outrage her modesty",
    74: "Sexual harassment and punishment for sexual harassment",
    75: "Assault or use of criminal force to woman with intent to disrobe",
    76: "Voyeurism",
    77: "Stalking",
    79: "Word, gesture or act intended to insult the modesty of a woman",
    80: "Dowry death",
    81: "Causing miscarriage without woman's consent",
    82: "Death caused by act done with intent to cause miscarriage",
    83: "Act done with intent to prevent child being born alive or to cause it to die after birth",
    84: "Causing death of quick unborn child by act amounting to culpable homicide",
    85: "Husband or relative of husband of a woman subjecting her to cruelty",
    86: "Cruelty defined",
    100: "Culpable homicide",
    101: "Murder",
    102: "Culpable homicide by causing death of person other than person whose death was intended",
    103: "Punishment for murder",
    104: "Punishment for murder by life-convict",
    105: "Culpable homicide not amounting to murder",
    106: "Causing death by negligence",
    107: "Organised crime",
    108: "Petty organised crime",
    109: "Attempt to murder",
    110: "Attempt to commit culpable homicide",
    111: "Organised crime syndicate",
    112: "Petty organised crime or gang offence",
    113: "Terrorist act",
    114: "Hurt",
    115: "Voluntarily causing hurt",
    116: "Grievous hurt",
    117: "Voluntarily causing grievous hurt",
    118: "Voluntarily causing hurt or grievous hurt by dangerous weapons or means",
    119: "Voluntarily causing hurt or grievous hurt to extort property, or to constrain to an illegal act",
    120: "Voluntarily causing hurt or grievous hurt to deter public servant from his duty",
    121: "Voluntarily causing hurt or grievous hurt on provocation",
    122: "Act endangering life or personal safety of others",
    123: "Causing hurt by act endangering life or personal safety of others",
    124: "Causing grievous hurt by act endangering life or personal safety of others",
    125: "Act endangering life or personal safety of others",
    126: "Wrongful restraint",
    127: "Wrongful confinement",
    137: "Kidnapping",
    138: "Abduction",
    139: "Kidnapping or abducting in order to murder",
    140: "Kidnapping or abducting with intent secretly and wrongfully to confine person",
    141: "Kidnapping or abducting woman to compel her marriage, etc.",
    142: "Kidnapping or abducting in order to subject person to grievous hurt, slavery, etc.",
    143: "Habitually dealing in slaves",
    144: "Selling minor for purposes of prostitution, etc.",
    145: "Buying minor for purposes of prostitution, etc.",
    146: "Trafficking of person",
    147: "Unlawful compulsory labour",
    303: "Theft",
    304: "Punishment for theft",
    305: "Theft in dwelling house, etc.",
    306: "Theft by clerk or servant of property in possession of master",
    307: "Theft after preparation made for causing death, hurt or restraint in order to the committing of the theft",
    308: "Extortion",
    309: "Robbery",
    310: "Dacoity",
    311: "Punishment for robbery",
    312: "Attempt to commit robbery",
    313: "Punishment for dacoity",
    316: "Criminal breach of trust",
    318: "Cheating",
    319: "Cheating by personation",
    351: "Criminal intimidation",
    352: "Intentional insult with intent to provoke breach of the peace",
    353: "Statements conducing to public mischief",
    356: "Defamation",
    358: "Repeal and savings"
}

BNSS_TITLES = {
    1: "Short title, extent and commencement",
    2: "Definitions",
    3: "Construction of references",
    4: "Trial of offences under Bharatiya Nyaya Sanhita and other laws",
    5: "Saving",
    6: "Classes of Criminal Courts",
    7: "Territorial divisions",
    8: "Court of Session",
    9: "Courts of Judicial Magistrates",
    10: "Chief Judicial Magistrate and Additional Chief Judicial Magistrate, etc.",
    11: "Special Judicial Magistrates",
    12: "Local jurisdiction of Judicial Magistrates",
    13: "Subordination of Judicial Magistrates",
    14: "Executive Magistrates",
    15: "Special Executive Magistrates",
    16: "Local jurisdiction of Executive Magistrates",
    17: "Subordination of Executive Magistrates",
    18: "Public Prosecutors",
    19: "Assistant Public Prosecutors",
    20: "Directorate of Prosecution",
    21: "Courts by which offences are triable",
    22: "Sentences which High Courts and Sessions Judges may pass",
    23: "Sentences which Magistrates may pass",
    35: "When police may arrest without warrant",
    36: "Arrest on refusal to give name and residence",
    37: "Arrest by private person and procedure on such arrest",
    38: "Arrest by Magistrate",
    39: "Protection of members of Armed Forces from arrest",
    40: "Arrest how made",
    41: "Search of place entered by person sought to be arrested",
    42: "Pursuit of offenders into other jurisdictions",
    43: "No unnecessary restraint",
    44: "Search of arrested person",
    45: "Power to seize offensive weapons",
    46: "Medical examination of accused person",
    47: "Examination of person accused of rape by medical practitioner",
    48: "Identification of person arrested",
    49: "Procedure when police officer deputes subordinate to arrest without warrant",
    50: "Person arrested to be informed of grounds of arrest and of right to bail",
    51: "Obligation of person making arrest to inform about the arrest, etc., to nominated person",
    52: "Person arrested to be taken before Magistrate or officer in charge of police station",
    53: "Person arrested not to be detained more than twenty-four hours",
    54: "Police to report apprehensions",
    55: "Discharge of person apprehended",
    56: "Power on escape to pursue and retake",
    57: "Provisions of Chapter to apply to arrests under section 56",
    173: "Information in cognizable cases (First Information Report / FIR)",
    174: "Information as to non-cognizable cases and investigation of such cases",
    175: "Police officer's power to investigate cognizable case",
    176: "Procedure for investigation",
    179: "Police officer's power to require attendance of witnesses",
    180: "Examination of witnesses by police",
    183: "Recording of confessions and statements",
    187: "Procedure when investigation cannot be completed in twenty-four hours (Remand)",
    193: "Report of police officer on completion of investigation (Chargesheet)",
    478: "In what cases bail to be taken (Bailable offences)",
    479: "Maximum period for which an undertrial prisoner can be detained",
    480: "When bail may be taken in case of non-bailable offence",
    482: "Direction for grant of bail to person apprehending arrest (Anticipatory bail)",
    483: "Special powers of High Court or Court of Session regarding bail",
    528: "Saving of inherent powers of High Court"
}

def clean_statute_body(text: str) -> str:
    """Removes Gazette headers, footers, line artifacts, and margin noise."""
    # Remove Gazette header blocks
    text = re.sub(r'(?i)THE GAZETTE OF INDIA EXTRAORDINARY', '', text)
    text = re.sub(r'(?i)\[Part II.*?\]', '', text)
    text = re.sub(r'Sec\.\s*1\]', '', text)
    text = re.sub(r'_{5,}', '', text)
    # Remove lines that are just numbers (page numbers)
    lines = []
    for l in text.split('\n'):
        stripped = l.strip()
        if stripped.isdigit() and len(stripped) <= 4:
            continue
        lines.append(l)
    text = '\n'.join(lines)
    # Collapse multiple blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def split_ipc():
    with open("data/cleaned/IPC_1860.txt", "r", encoding="utf-8") as f:
        text = f.read()
    
    # Skip Table of Contents: enactment starts at second "1. Title and extent"
    s1_matches = [m.start() for m in re.finditer(r'1\.\s*Title and extent', text)]
    enact_text = text[s1_matches[-1]:]
    
    # Split by section pattern: '\n<number>[A-Z]?. <Title>.[—\u2014]'
    # Sections in enactment: e.g. '302. Punishment for murder.—'
    pattern = re.compile(r'(?:^|\n)\s*(\d+[A-Z]?)\.\s*([^\n\u2014\.\-]+?)[\.\u2014\-]+', re.MULTILINE)
    matches = list(pattern.finditer(enact_text))
    
    sections = []
    for i in range(len(matches)):
        m = matches[i]
        sec_num = m.group(1).strip()
        sec_title = m.group(2).strip()
        start = m.start()
        end = matches[i+1].start() if i+1 < len(matches) else len(enact_text)
        body = enact_text[start:end].strip()
        body = clean_statute_body(body)
        
        # If title is a footnote like "Subs. by", skip or fix
        if sec_title.lower().startswith(("subs.", "ins.", "the words", "omitted")):
            continue
            
        sections.append({
            "doc_id": "IPC_1860",
            "act_name": "Indian Penal Code, 1860",
            "section_number": sec_num,
            "title": sec_title,
            "text": body,
            "year": 1860,
            "citation": "Act 45 of 1860"
        })
    return sections

def split_crpc():
    with open("data/cleaned/CrPC_1973.txt", "r", encoding="utf-8") as f:
        text = f.read()
        
    # Skip Table of Contents: enactment starts at:
    p_enact = text.find("CHAPTER I\nPRELIMINARY\n1. Short title")
    # End before amendment act at end
    p_end = text.find("THE CODE OF CRIMINAL PROCEDURE (AMENDMENT) ACT, 2005")
    enact_text = text[p_enact:p_end] if p_end != -1 else text[p_enact:]
    
    pattern = re.compile(r'(?:^|\n)\s*(\d+[A-Z]?)\.\s*([^\n\u2014\.\-]+?)[\.\u2014\-]+', re.MULTILINE)
    matches = list(pattern.finditer(enact_text))
    
    sections = []
    for i in range(len(matches)):
        m = matches[i]
        sec_num = m.group(1).strip()
        sec_title = m.group(2).strip()
        start = m.start()
        end = matches[i+1].start() if i+1 < len(matches) else len(enact_text)
        body = enact_text[start:end].strip()
        body = clean_statute_body(body)
        
        if sec_title.lower().startswith(("subs.", "ins.", "the words", "omitted")):
            continue
            
        sections.append({
            "doc_id": "CrPC_1973",
            "act_name": "Code of Criminal Procedure, 1973",
            "section_number": sec_num,
            "title": sec_title,
            "text": body,
            "year": 1974,
            "citation": "Act 2 of 1974"
        })
    return sections

def split_bns():
    with open("data/cleaned/BNS_2023.txt", "r", encoding="utf-8") as f:
        text = f.read()
        
    expected_sec = 1
    sec_positions = []
    pos = 0
    while expected_sec <= 358 and pos < len(text):
        pattern = rf'(?:^|\n)\s*{expected_sec}\.\s*(?:\([0-9a-zA-Z]+\)|[A-Z])'
        m = re.search(pattern, text[pos:])
        if not m:
            pattern2 = rf'(?:^|\n)\s*{expected_sec}\.\s*'
            m = re.search(pattern2, text[pos:])
        if m:
            actual_pos = pos + m.start()
            sec_positions.append((expected_sec, actual_pos))
            pos = actual_pos + len(m.group(0))
            expected_sec += 1
        else:
            expected_sec += 1
            
    sections = []
    for i in range(len(sec_positions)):
        sec_num, start = sec_positions[i]
        end = sec_positions[i+1][1] if i+1 < len(sec_positions) else len(text)
        body = text[start:end].strip()
        body = clean_statute_body(body)
        
        # Determine title
        title = BNS_TITLES.get(sec_num, "")
        if not title:
            # fallback heuristic: take first line or words up to first period
            first_line = body.split("\n")[0]
            clean_first = re.sub(r'^\d+\.\s*(?:\([0-9a-zA-Z]+\)\s*)?', '', first_line)
            title = clean_first[:60].strip()
            
        sections.append({
            "doc_id": "BNS_2023",
            "act_name": "Bharatiya Nyaya Sanhita, 2023",
            "section_number": str(sec_num),
            "title": title,
            "text": body,
            "year": 2023,
            "citation": "Act 45 of 2023"
        })
    return sections

def split_bnss():
    with open("data/cleaned/BNSS_2023.txt", "r", encoding="utf-8") as f:
        text = f.read()
        
    # Section 1 starts at "1. (1) This Act may be called"
    p1 = text.find('1. (1) This Act may be called')
    if p1 != -1:
        text = text[p1:]
        
    expected_sec = 1
    sec_positions = []
    pos = 0
    while expected_sec <= 531 and pos < len(text):
        pattern = rf'(?:^|\n)\s*{expected_sec}\.\s*(?:\([0-9a-zA-Z]+\)|[A-Z])'
        m = re.search(pattern, text[pos:])
        if not m:
            pattern2 = rf'(?:^|\n)\s*{expected_sec}\.\s*'
            m = re.search(pattern2, text[pos:])
        if m:
            actual_pos = pos + m.start()
            sec_positions.append((expected_sec, actual_pos))
            pos = actual_pos + len(m.group(0))
            expected_sec += 1
        else:
            expected_sec += 1
            
    sections = []
    for i in range(len(sec_positions)):
        sec_num, start = sec_positions[i]
        end = sec_positions[i+1][1] if i+1 < len(sec_positions) else len(text)
        body = text[start:end].strip()
        body = clean_statute_body(body)
        
        title = BNSS_TITLES.get(sec_num, "")
        if not title:
            first_line = body.split("\n")[0]
            clean_first = re.sub(r'^\d+\.\s*(?:\([0-9a-zA-Z]+\)\s*)?', '', first_line)
            title = clean_first[:60].strip()
            
        sections.append({
            "doc_id": "BNSS_2023",
            "act_name": "Bharatiya Nagarik Suraksha Sanhita, 2023",
            "section_number": str(sec_num),
            "title": title,
            "text": body,
            "year": 2023,
            "citation": "Act 46 of 2023"
        })
    return sections

def chunk_sections(all_sections, max_chunk_chars=1500):
    final_chunks = []
    for sec in all_sections:
        act_name = sec["act_name"]
        sec_num = sec["section_number"]
        title = sec["title"]
        body = sec["text"]
        doc_id = sec["doc_id"]
        
        # Clean prefix
        base_prefix = f"{act_name} | Section {sec_num} | {title}"
        
        if len(body) <= max_chunk_chars:
            chunk_text = f"{base_prefix}\n\n{body}"
            chunk_id = f"{doc_id}_sec_{sec_num}"
            final_chunks.append({
                "id": chunk_id,
                "text": chunk_text,
                "metadata": {
                    "document_id": doc_id,
                    "act_name": act_name,
                    "section_number": sec_num,
                    "section_title": title,
                    "court": "Parliament of India",
                    "year": sec["year"],
                    "case_name": act_name,
                    "judgment_date": str(sec["year"]),
                    "citation": sec["citation"],
                    "source": "Statute",
                    "document_type": "statute",
                    "legal_section": f"Section {sec_num}"
                }
            })
        else:
            # Split long sections into parts by paragraph/sentence
            paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
            parts = []
            curr_part = ""
            for p in paragraphs:
                if len(curr_part) + len(p) + 2 <= max_chunk_chars:
                    curr_part = (curr_part + "\n\n" + p).strip()
                else:
                    if curr_part:
                        parts.append(curr_part)
                    # if a single paragraph is larger than max_chunk_chars, split by sentences
                    if len(p) > max_chunk_chars:
                        sentences = re.split(r'(?<=[.;])\s+', p)
                        sub_part = ""
                        for s in sentences:
                            if len(sub_part) + len(s) + 1 <= max_chunk_chars:
                                sub_part = (sub_part + " " + s).strip()
                            else:
                                if sub_part:
                                    parts.append(sub_part)
                                sub_part = s
                        if sub_part:
                            parts.append(sub_part)
                        curr_part = ""
                    else:
                        curr_part = p
            if curr_part:
                parts.append(curr_part)
                
            for idx, part_text in enumerate(parts, 1):
                part_prefix = f"{act_name} | Section {sec_num} (Part {idx}/{len(parts)}) | {title}"
                chunk_text = f"{part_prefix}\n\n{part_text}"
                chunk_id = f"{doc_id}_sec_{sec_num}_part_{idx}"
                final_chunks.append({
                    "id": chunk_id,
                    "text": chunk_text,
                    "metadata": {
                        "document_id": doc_id,
                        "act_name": act_name,
                        "section_number": sec_num,
                        "section_title": title,
                        "part": idx,
                        "total_parts": len(parts),
                        "court": "Parliament of India",
                        "year": sec["year"],
                        "case_name": act_name,
                        "judgment_date": str(sec["year"]),
                        "citation": sec["citation"],
                        "source": "Statute",
                        "document_type": "statute",
                        "legal_section": f"Section {sec_num}"
                    }
                })
    return final_chunks

def main():
    print("Extracting sections from all 4 statutes...")
    ipc_secs = split_ipc()
    print(f"IPC sections parsed: {len(ipc_secs)}")
    
    crpc_secs = split_crpc()
    print(f"CrPC sections parsed: {len(crpc_secs)}")
    
    bns_secs = split_bns()
    print(f"BNS sections parsed: {len(bns_secs)}")
    
    bnss_secs = split_bnss()
    print(f"BNSS sections parsed: {len(bnss_secs)}")
    
    all_secs = ipc_secs + crpc_secs + bns_secs + bnss_secs
    print(f"\nTotal raw sections parsed: {len(all_secs)}")
    
    chunks = chunk_sections(all_secs)
    print(f"Total logical chunks after size splitting: {len(chunks)}")
    
    # Chunk breakdown
    counts = {}
    for c in chunks:
        doc_id = c["metadata"]["document_id"]
        counts[doc_id] = counts.get(doc_id, 0) + 1
        
    print("\n--- CHUNK COUNTS BY STATUTE ---")
    for doc_id, cnt in sorted(counts.items()):
        print(f"  {doc_id}: {cnt} chunks")
        
    # Save to data/statute_chunks.jsonl
    out_file = Path("data/statute_chunks.jsonl")
    with open(out_file, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"\nSaved {len(chunks)} chunks to {out_file}")

if __name__ == "__main__":
    main()
