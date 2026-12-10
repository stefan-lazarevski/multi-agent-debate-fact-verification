# Error analysis on the first 100 claims without evidence

False SUPPORTS = gold REFUTES but the system said SUPPORTS (too trusting). False REFUTES = gold SUPPORTS but the system said REFUTES (too strict). Judges and the jury give one verdict per debate (2 per claim), baselines one per claim.

## Errors per system

| System | Items | Errors | False SUPPORTS | False REFUTES | Invalid |
|---|---|---|---|---|---|
| judge_gemini | 200 | 23 | 7 | 16 | 0 |
| judge_gpt_oss | 200 | 37 | 6 | 31 | 0 |
| judge_qwen | 200 | 33 | 8 | 25 | 0 |
| jury | 200 | 25 | 3 | 22 | 0 |
| B1_gemini | 100 | 13 | 5 | 8 | 0 |
| B2_gemini | 100 | 4 | 2 | 2 | 0 |
| B1_gpt_oss | 100 | 14 | 3 | 11 | 0 |
| B2_gpt_oss | 100 | 2 | 0 | 2 | 0 |
| B1_qwen | 100 | 18 | 8 | 10 | 0 |
| B2_qwen | 100 | 6 | 5 | 1 | 0 |
| B3_no_fever | 100 | 6 | 3 | 3 | 0 |
| B3_with_fever | 100 | 1 | 0 | 1 | 0 |

## Debate judge vs the same model alone without evidence (B1)

Every debate is paired with the B1 answer of the same model on the same claim.

| Model | Only debate right (B1 said false SUPPORTS) | Only debate right (B1 said false REFUTES) | Only B1 right (judge said false SUPPORTS) | Only B1 right (judge said false REFUTES) | Both wrong |
|---|---|---|---|---|---|
| gemini | 4 | 7 | 1 | 7 | 15 |
| gpt_oss | 5 | 9 | 5 | 18 | 14 |
| qwen | 12 | 5 | 4 | 10 | 19 |

## Wrong verdicts: who argued the side that persuaded the judge

| Judge | gemini argued the wrong side | gpt_oss argued the wrong side |
|---|---|---|
| gemini | 10 | 13 |
| gpt_oss | 10 | 27 |
| qwen | 17 | 16 |

## Hard claims (41)

Claims where at least one system without evidence was wrong (B2 and B3 left out). For judges, the debate is given as which model argued PRO.

| Claim | Gold | Evidence (start) | Wrong systems |
|---|---|---|---|
| Rupert Murdoch is the Chairman of News Corporation. | SUPPORTS | Murdoch thus had full control as Chairman and CEO of global media holding company News Corporation,  | 10: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gemini (gpt_oss_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro), B1_gemini, B1_qwen |
| UNESCO's City of Literature program was launched in May of 2004. | SUPPORTS | UNESCO's City of Literature program is part of its Creative Cities Network which was launched in 200 | 10: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gemini (gpt_oss_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro), B1_gemini, B1_qwen |
| Islamabad has fifteen universities. | SUPPORTS | The city is home to sixteen universities, including the Quaid-e-Azam University and NUST. | 10: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_gemini (gpt_oss_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro), B1_gemini, B1_gpt_oss, B1_qwen |
| The Republic of China and the People's Republic of China claim to be the official governments of China. | REFUTES | Governed by the Communist Party of China, it exercises jurisdiction over 22 provinces, five autonomo / The Communist Party of China (CPC) is the founding and ruling political party of the People's Republ | 8: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gemini (gpt_oss_pro), jury (gemini_pro), B1_gemini, B1_gpt_oss, B1_qwen |
| Heath Ledger directed music videos. | SUPPORTS | He also produced and directed music videos and aspired to be a film director. | 8: judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro), B1_gpt_oss, B1_qwen |
| The Good German starred Tobey Maguire. | SUPPORTS | It was directed by Steven Soderbergh, and stars George Clooney, Cate Blanchett, and Tobey Maguire. | 8: judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gemini (gpt_oss_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro), B1_gemini |
| Quay premiered at a movie theater. | SUPPORTS | The film premiered at the Film Forum theatre in New York City on 19 August 2015. / Film Forum is a nonprofit movie theater at 209 West Houston Street in Hudson Square, Manhattan. | 8: judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro), B1_gpt_oss, B1_qwen |
| Joe Walsh was inducted in 2001. | SUPPORTS | As a member of the Eagles, Walsh was inducted into the Rock and Roll Hall of Fame in 1998, and into  | 7: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), B1_gemini, B1_gpt_oss |
| Numb was part of a 2011 DLC for Rock Band 3. | SUPPORTS | In January 2011, "Numb" was released in a Linkin Park DLC pack for Rock Band 3. | 7: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gemini (gpt_oss_pro), jury (gemini_pro), B1_gpt_oss, B1_qwen |
| Quay had its first public showing at a nonprofit movie theater. | SUPPORTS | The film premiered at the Film Forum theatre in New York City on 19 August 2015. / Film Forum is a nonprofit movie theater at 209 West Houston Street in Hudson Square, Manhattan. | 7: judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), B1_gemini, B1_gpt_oss, B1_qwen |
| Akon has had three songs certified as 2 × platinum. | SUPPORTS | Akon has had four songs certified as 3 × platinum, three songs certified as 2 × platinum, more than  | 7: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), B1_gpt_oss, B1_qwen |
| Military deception overlaps with a type of warfare. | SUPPORTS | As a form of strategic use of information (disinformation), it overlaps with psychological warfare. | 6: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gemini_pro), jury (gpt_oss_pro) |
| Quay premiered in the 2010s. | SUPPORTS | The film premiered at the Film Forum theatre in New York City on 19 August 2015. | 6: judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), jury (gemini_pro), B1_gemini, B1_gpt_oss, B1_qwen |
| Kelly Preston was not in Broken Bridges. | REFUTES | She also starred in the films The Cat in the Hat, Old Dogs, and Broken Bridges. | 5: judge_qwen (gemini_pro), judge_gemini (gpt_oss_pro), B1_gemini, B1_gpt_oss, B1_qwen |
| Tangled is an audio book. | REFUTES | Tangled is a 2010 American 3D computer-animated musical fantasy-comedy film produced by Walt Disney  / Before the film's release, its title was changed from Rapunzel to Tangled, reportedly to market the  | 5: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), judge_gpt_oss (gpt_oss_pro), jury (gemini_pro) |
| The New England Patriots lost five Super Bowls. | REFUTES | The team owns the record for most Super Bowls reached (seven) and won (five) by a head coach–quarter | 5: judge_gemini (gpt_oss_pro), judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gpt_oss_pro), B1_gemini |
| John Dolmayan was born on July 15, 1973. | SUPPORTS | John Hovig Dolmayan (Ջոն Դոլմայան, born July 15, 1973) is a Lebanese-born Armenian–American songwrit | 5: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), jury (gemini_pro), B1_gemini |
| Fiji Hindi has been subject to impact by Magahi and other Bihari languages. | SUPPORTS | It is an Eastern Hindi language that has been subject to considerable influence by Awadhi, Bhojpuri, | 4: judge_gemini (gemini_pro), judge_gpt_oss (gemini_pro), judge_qwen (gemini_pro), jury (gemini_pro) |
| A monk practices asceticism. | SUPPORTS | A monk ([mʌŋk], from μοναχός, monachos, "single, solitary" and Latin monachus) is a person who pract | 3: judge_gpt_oss (gpt_oss_pro), judge_qwen (gpt_oss_pro), jury (gpt_oss_pro) |
| The Danish language is spoken in Sweden. | SUPPORTS | There are also minor Danish-speaking communities in Norway, Sweden, Spain, the United States, Canada / Sweden (Konungariket Sverige), is a Scandinavian country in Northern Europe. | 3: judge_gpt_oss (gemini_pro), judge_qwen (gpt_oss_pro), B1_gpt_oss |
| See You on the Other Side was involved with a cinematic production team. | REFUTES | The album is best known for the involvement of renowned production team 'The Matrix', best known for | 3: judge_gemini (gemini_pro), B1_gemini, B1_qwen |
| The principal photography of The Disaster Artist (film) started on the 9th. | REFUTES | Principal photography of the film began on December 8, 2015. | 2: judge_qwen (gpt_oss_pro), B1_gpt_oss |
| John Goodman is a singer. | REFUTES | John Stephen Goodman (born June 20, 1952) is an American actor. | 2: judge_gemini (gemini_pro), B1_gemini |
| The Battle of the Trebia took place south of the Trebbia's confluence with the Po river in the province of Piacenza. | SUPPORTS | The battle took place in the flat country of the Province of Piacenza on the left bank of the Trebbi | 2: judge_gpt_oss (gemini_pro), B1_gpt_oss |
| West Virginia borders Maryland to the northeast. | SUPPORTS | It is bordered by Virginia to the southeast, Kentucky to the southwest, Ohio to the northwest, Penns | 2: judge_gpt_oss (gemini_pro), judge_qwen (gpt_oss_pro) |
| David Attenborough did not serve as controller of BBC Two. | REFUTES | He is also a former senior manager at the BBC, having served as controller of BBC Two and director o | 2: judge_gpt_oss (gpt_oss_pro), B1_qwen |
| Capsicum chinense is never known as the "bonnet pepper". | REFUTES | Capsicum chinense, commonly known as the "bonnet pepper" is a species of chili pepper native to the  | 2: judge_qwen (gpt_oss_pro), B1_qwen |
| A.J. Styles is a heavyweight. | SUPPORTS | While in TNA, Styles held the NWA World Heavyweight Championship three times and the TNA World Heavy / In 2014, he signed with New Japan Pro-Wrestling (NJPW) and won the IWGP Heavyweight Championship in  | 2: judge_gpt_oss (gemini_pro), B1_qwen |
| House of Balloons is something other than a mixtape. | REFUTES | House of Balloons is the debut mixtape by Canadian singer The Weeknd. | 2: judge_qwen (gpt_oss_pro), B1_qwen |
| Awkward Black Girl was created by Issa Rae. | SUPPORTS | The Mis-Adventures of Awkward Black Girl (often simply referred to as Awkward Black Girl) is an Amer | 1: judge_gpt_oss (gemini_pro) |
| Humphrey Bogart does acting. | SUPPORTS | Humphrey DeForest Bogart ([ˈboʊgɑrt] December 25, 1899January 14, 1957) was an American screen and s / Bogart began acting in 1921 after a hitch in the U.S. Navy in World War I and little success in vari | 1: judge_gpt_oss (gemini_pro) |
| The 100 is a TV series following a group of swans. | REFUTES | The series follows a group of teens: Clarke Griffin (Eliza Taylor), Bellamy Blake (Bob Morley), Octa | 1: judge_qwen (gemini_pro) |
| Johann Wolfgang von Goethe published part of Faust in 1808. | SUPPORTS | During this period, Goethe published his second novel, Wilhelm Meister's Apprenticeship, the verse e | 1: judge_gpt_oss (gemini_pro) |
| Bradley Fuller refuses to partner with Andrew Form. | REFUTES | He co-owns Platinum Dunes, partnering with both Michael Bay and Andrew Form. | 1: judge_gpt_oss (gpt_oss_pro) |
| Trevor Griffiths was born in 1935. | SUPPORTS | Trevor Griffiths (born 4 April 1935, Ancoats, Manchester), is an English dramatist. | 1: judge_gemini (gpt_oss_pro) |
| Papua was formerly called a different name. | SUPPORTS | It was formerly called Irian Jaya (before that West Irian or Irian Barat) and comprised all of Indon | 1: judge_gpt_oss (gemini_pro) |
| Island Records was founded in the late 1950s. | SUPPORTS | It was founded by Chris Blackwell, Graeme Goodall and Leslie Kong in Jamaica in 1959. | 1: judge_gemini (gemini_pro) |
| Two and a Half Men starred a person. | SUPPORTS | Originally starring Charlie Sheen, Jon Cryer, and Angus T. Jones, the series was about a hedonistic  / Carlos Irwin Estévez (born September 3, 1965), known professionally as Charlie Sheen, is an American | 1: judge_gpt_oss (gemini_pro) |
| Mickey Rourke appeared in a superhero film based on a Marvel Comics character. | SUPPORTS | Since then, Rourke has appeared in several commercially successful films including the 2010 films Ir / Iron Man 2 is a 2010 American superhero film based on the Marvel Comics character Iron Man, produced | 1: B1_gpt_oss |
| Knocked Up grossed $259 million worldwide. | REFUTES | The film was released on June 1, 2007 to box office success, grossing $219 million worldwide, and ac / Knocked Up is a 2007 American romantic comedy film written, directed, and co-produced by Judd Apatow | 1: B1_qwen |
| Jeong Hyeong-don was born in 1948. | REFUTES | Jeong Hyeong-don (born February 7, 1978) is a South Korean comedian and entertainer under FNC Entert | 1: B1_qwen |
