#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <math.h>
#include <windows.h>

void comp_v_comp();
void coup_comp3(int JEU[6][7], int Joueur, int p, int i_j[2], int n, int debut, int feedback, int niveau, int algo);
int Alpha_beta(int JEU[6][7], int Joueur, int p, int coup_avance,int debut,int alpha, int beta);
int Nega_max(int JEU[6][7], int Joueur, int p, int coup_avance,int debut);
int Min(int JEU[6][7], int Joueur, int p, int coup_avance,int debut);
int Max(int JEU[6][7], int Joueur, int p, int coup_avance,int debut);
void coup_comp2(int JEU[6][7], int Joueur, int p, int i_j[2], int n,int debut, int feedback);
int coup_avance(int n,int JEU[6][7]);
int evaluation(int JEU[6][7],int joueur,int debut);
int bas_colonne(int JEU[6][7],int colonnes);
void Color(int couleurDuTexte,int couleurDeFond);
int nb_colonnes_pleines(int JEU[6][7]);
float prob(int JEU[6][7], int i, int j, int Joueur,int p,int compteur, int base, int coup_avance);
void coup_comp1(int JEU[6][7],int Joueur,int i_j[2],int n, int feedback);
void coup_joueur(int JEU[6][7],int joueur,int i_j[2]);
void ini_jeux(int JEU[6][7]);
int IA_1(int JEU[6][7],int no_joueur, int p);
int victoire2(int JEU[6][7], int i, int j, int Joueur, int p);
void affichage(int JEU[6][7]);
void p_v_comp();
void p_v_p();

int main(int argc, char *argv[]){
    Color(15,0);
    int choix1='1';
    
    while(choix1!='4'){
    system("cls");        
    printf("\n                CONNECT FOUR ULTIMATE \n \n  ");
    printf("    by GIRARD Alexandre and PELLERIN Jonathan\n\n\n\n\n");
    printf("                 1 : Human vs. Human\n\n");
    printf("                 2 : Human vs. Computer\n\n");
    printf("                 3 : Computer vs. Computer\n\n");
    printf("                 4 : Exit\n\n");
    printf("\n\n\n                 Choose your destiny : ");
    
    
    do{
         choix1=(char)getch();
         }while((choix1!='1')&(choix1!='2')&(choix1!='3')&(choix1!='4'));
         
    if (choix1=='1') p_v_p();
    if (choix1=='2') p_v_comp();
    if (choix1=='3') comp_v_comp();
    
    } 
    return 0;
}

// Fonction p v comp

void p_v_comp(){ 
    
 int n=0;   // nombre de coup joué
 int i_j[2];  // position du dernier coup joué
 int VIC=0;    // 1 = victoire
 int JEU[6][7];
 char ok='1';     // bool nouvelle partie
 
 char premier_coup;
 int Joueur; // joueur humain = 1  ordinateur = -1
 int choix_difficulte;
 
       
      
      system("cls");
      printf("\n\n Choose the first to play \n\n");
      printf("\n 1 : YOU @ Player 1 \n");
      printf("\n 2 : COMPUTER @ Player 99 \n");
      
      do{
         premier_coup=(char)getch();
         }while((premier_coup!='1')&(premier_coup!='2'));
         
      system("cls");
      printf("\n\n Difficulty level\n\n");
      Color(10,0);
      printf("\n 1 : Young Padawan (Prob) \n");
      Color(2,0);
      printf("\n 2 : Jedi Knight (Alpha Beta)\n");
      Color(14,0);
      printf("\n 3 : Jedi Master (Alpha Beta +2)\n");
      Color(12,0);
      printf("\n 4 : Sith Lord (Alpha Beta +4 & Alpha Beta II)\n");
      Color(15,0);
      printf("\n\n Specials Computers \n\n");
      printf("\n 5 : Min Max \n");
      Color(15,0);
      printf("\n 6 : Nega Max \n");
      Color(15,0);
      printf("\n 7 : Alpha Beta II +6\n");
      Color(15,0);

      do{
         choix_difficulte=(char)getch();
         }while((choix_difficulte!='1')&(choix_difficulte!='2')&(choix_difficulte!='3')&(choix_difficulte!='4')&(choix_difficulte!='5')&(choix_difficulte!='6')&(choix_difficulte!='7')&(choix_difficulte!='8'));  
         
         system("cls");
      printf("\n\n Feedback from computer\n\n");
      printf("\n 1 : Yes  \n");
      printf("\n 2 : no \n");
      
     int feedback;
      do{
         feedback=(char)getch();
         }while((feedback!='1')&(feedback!='2'));  
         
         
   while(ok=='1'){
      
      n=0;    
      
      ini_jeux(JEU);
      affichage(JEU);
      
      // suavegarde premier coup
      int debut; 
      debut=1;
      
      if (premier_coup=='2'){
                          debut=-1;
                          n++;
                          Joueur=-1;
                          JEU[5][3]=Joueur;
                          affichage(JEU);
                          }
                          
      int eval;

      while(n<42){
                  Joueur=1;
                  //eval=evaluation(JEU,Joueur,debut);
                  //printf("eval : %d \n",eval);
                  Color(9,0);
                  coup_joueur(JEU,Joueur,i_j);
                  Color(15,0);
                  n++;
      
                  affichage(JEU);
                  
                  VIC=victoire2(JEU,i_j[0],i_j[1],Joueur,4);
                  if (VIC==1){
                     Color(9,0);
                     printf("\a\aYOU WIN");
                  if (choix_difficulte=='1') printf(" vs Young Padwan\n");
                  else if (choix_difficulte=='2') printf(" vs. Jedi Knight\n");
                  else if (choix_difficulte=='3') printf(" vs. Jedi Master\n");
                  else if (choix_difficulte=='4') printf(" vs. Sith Lord!!!!   DUDE! you are a machine!!!\n");
                  else if (choix_difficulte=='5') printf(" vs. Min Max\n");
                  else if (choix_difficulte=='6') printf(" vs. Nega Max\n");
                  else if (choix_difficulte=='7') printf(" vs. Alpha Beta\n");
                     Color(15,0);
                     /*sleep(1500);
                     printf("\n Joueur 99 dit :\n Bien jouer... mais peu tu le refaire\n La est la question!\n");
                     sleep(1000);*/
                     break;
                     }
                  if (n==42) {
                             break;
                             }
      
                  //eval=evaluation(JEU,Joueur,debut);
                  //printf("eval : %d \n",eval);
                  //getch();
                  Joueur=-Joueur;
                  if (choix_difficulte=='1') coup_comp1(JEU,Joueur,i_j,n,feedback);
                  else if (choix_difficulte=='2') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,1,1);
                  else if (choix_difficulte=='3') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,2,1);
                  else if (choix_difficulte=='4') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,3,1);
                  else if (choix_difficulte=='5') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,1,2);
                  else if (choix_difficulte=='6') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,1,3);
                  else if (choix_difficulte=='7') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,4,4);
                  
                  n++;
                  
                  affichage(JEU);
                  VIC=victoire2(JEU,i_j[0],i_j[1],Joueur,4);
                  if (VIC==1){
                     Color(12,0);
                     if (choix_difficulte=='1') printf("\a\a Young Padwan (PLAYER 99) WIN THE GAME!\n");
                     else if (choix_difficulte=='2') printf("\a\a Jedi Knight (PLAYER 99) WIN THE GAME!\n");
                     else if (choix_difficulte=='3') printf("\a\a Jedi Master (PLAYER 99) WIN THE GAME!\n");
                     else if (choix_difficulte=='4') printf("\a\a Sith Lord (PLAYER 99) WIN THE GAME!\n");
                     else if (choix_difficulte=='5') printf("\a\a Min Max (PLAYER 99) WIN THE GAME!\n");
                     else if (choix_difficulte=='6') printf("\a\a Nega Max(PLAYER 99) WIN THE GAME!\n");
                     else if (choix_difficulte=='7') printf("\a\a Alpha Beta II (PLAYER 99) WIN THE GAME!\n");
                     Color(15,0);
                     /*sleep(2000);
                     printf("\n Joueur 99 dit :\n\n MOUAHAHAHAH!!!\n");
                     sleep(1000);
                     printf(" \n AHAHAHAH!!!\n");
                     sleep(1000);
                     printf("\n Pret pour une autre raclee???\n\n");
                     sleep(1000);*/
                     break;
                     }
                  }
                  
      if (n==42) printf("DRAW!\n");      
                  
      printf("\n Rematch ?\n");
      printf("\n 0 : No \n");
      printf("\n 1 : Yes  \n");
      
      do{
         ok=(char)getch();
         }while((ok!='1')&(ok!='0'));           
                  
      }
}

// Fonction pvp

void p_v_p(){
     int JEU[6][7];
     int i_j[2];
      
    
    int Joueur;
    int VIC;
    int n;
    int ok='1';
    
    while (ok=='1'){
    ini_jeux(JEU);
    VIC=0;
    n=0;    
    
    while ((VIC==0)&(n!=42)) {
               Joueur=1;
               affichage(JEU);
               Color(9,0);
               coup_joueur(JEU,Joueur,i_j);
               Color(15,0);
               n++;
               affichage(JEU);

               VIC=victoire2(JEU,i_j[0],i_j[1],Joueur,4);
               if (VIC==1) break;
               
               Joueur=2;
               Color(12,0);
               coup_joueur(JEU,Joueur,i_j);
               Color(15,0);
               n++;
               affichage(JEU);

               VIC=victoire2(JEU,i_j[0],i_j[1],Joueur,4);
               if (VIC==1) break;

      }
      

      
    affichage(JEU);
    if (Joueur==1) Color(9,0);
    if (Joueur==2) Color(12,0);
    if (n<42) printf("\a\aPLAYER %d WIN THE GAME!\n",Joueur);
    Color(15,0);
    if (n==42) printf("DRAW!\n",Joueur);

    

      printf("\n Rematch ?\n");
      printf("\n 0 : No \n");
      printf("\n 1 : Yes  \n");
      
      do{
         ok=(char)getch();
         }while((ok!='1')&(ok!='0')); 
     }
}


//INITIALISATION DE MATRICE JEU
void ini_jeux(int JEU[6][7]){
                  int i,j;
                  for (i=0; i<=5; i++){
	                  for (j=0; j<=6; j++){
		              JEU[i][j] = 0;   // 0 = vide
                      }
                  }
                  }


// fonction affichage
void affichage(int JEU[6][7]){
     int i,j;
     int valeur_vide=0;
     int valeur_joueur=1;
  system("cls");
  printf("\n                CONNECT FOUR ULTIMATE \n \n  ");
  printf("    by GIRARD Alexandre and PELLERIN Jonathan  \n \n ");
  printf("\n    Column :  1   2   3   4   5   6   7\n ");
  printf("            ___________________________\n "); 
  for (i=0; i<=5; i++){ 
                        printf("\n\n            ");
                        for (j=0; j<=6; j++){ 
                                              if (JEU[i][j]==0){
                                                                printf("%3d ",0);
                                                                }
                                              else if (JEU[i][j]==1){
                                                   Color(9,0);
                                                   printf("%3d ",1);
                                                   Color(15,0);
                                                   }
                                              else if (JEU[i][j]==-1){
                                                   Color(12,0);
                                                   printf("%3d ",99);
                                                   Color(15,0);
                                                   }
                                              else if (JEU[i][j]==2){
                                                   Color(12,0);
                                                   printf("%3d ",2);
                                                   Color(15,0);
                                                   }

                                              }
                        }
                        printf("\n\n\n");
     }


// FONCTION COUP JOUEUR

void coup_joueur(int JEU[6][7],int Joueur,int i_j[2]){
     int i,j;
     char j_char;
     int bol=0;
     while (bol==0){
           printf("Player %d, choose a Column",Joueur);
           do{
              j_char=(char)getch();
              j=j_char-48;  // -48 pour passé de char a int
           }while((j>7)|(j<1));
           j--;
           i=bas_colonne(JEU,j);
           if (i!=512){
              bol=1;
           }
           else{
                printf("  Column %d is full! \n",j+1);
           } 
     }
     JEU[i][j]=Joueur;
     i_j[0]=i;
     i_j[1]=j;
}



// FONCTION VICTOIRE2 retourne 1 pour victoire en 0 pour non ( p pour nb a aligné pour vic) corrigé1

int victoire2(int JEU[6][7], int i, int j, int Joueur, int p){

  //DEBUT FONCTION VICTOIRE
  int VIC=0; 
  int SumVert=0;
  int SumHoriz=0;
  int SumD1=0;
  int SumD2=0;
  int I_inc;
  int J_inc;
  int D1i=i;
  int D1j=j;
  int D2i=i;
  int D2j=j;
  
  //LIGNE VERTICALE
  if (i<5){
      for (I_inc=i+1; I_inc<=5; I_inc++){
          if (JEU[I_inc][j]==Joueur){
             SumVert++;
             /*printf("\nI_inc:%d  SumVert:%d",I_inc,SumVert);
             system("pause");*/
             }
          else {
               break;
               }
          }
      }
  if (i>0){
      for (I_inc=i-1; I_inc>=0; I_inc--){
          if (JEU[I_inc][j]==Joueur){
             SumVert++;
             /*printf("\nI_inc:%d  SumVert:%d",I_inc,SumVert);
             system("pause");*/
             }
          else {
               break;
               }
          }
      }
  /*printf("\nSumVert:%d",SumVert);
  system("pause");*/
  if (SumVert>=p-1){
        VIC=1;
  }

    //LIGNE HORIZONTALE
  if (j<6){
      for (J_inc=j+1; J_inc<=6; J_inc++){
          if (JEU[i][J_inc]==Joueur){
             SumHoriz++;
             /*printf("\nJ_inc:%d  SumHoriz:%d",J_inc,SumHoriz);
             system("pause");*/
             }
          else {
               break;
               }
          }
      }
  if (j>0){
      for (J_inc=j-1; J_inc>=0; J_inc--){
          if (JEU[i][J_inc]==Joueur){
             SumHoriz++;
             /*printf("\nJ_inc:%d  SumHoriz:%d",J_inc,SumHoriz);
             system("pause");*/
             }
          else {
               break;
               }
          }
      }
  /*printf("\nSumHoriz:%d",SumHoriz);
  system("pause");*/
  if (SumHoriz>=p-1){
        VIC=1;
  }
  
  
   // Diagonale positive
  if ((j<6)&&(i<5)){
                while ((D1i!=5)&&(D1j!=6)){
                      D1i++;
                      D1j++;
                      if (JEU[D1i][D1j]==Joueur){
                                                 SumD1++;
                                                 }
                      else {
                           break;
                           }
                      }  
                }
  D1i=i;
  D1j=j;
                
  if ((j>0)&&(i>0)){
                    while ((D1i!=0)&&(D1j!=0)){
                          D1i--;
                          D1j--;
                          if (JEU[D1i][D1j]==Joueur){
                                                     SumD1++;
                                                     }
                          else{
                               break;
                               }
                          }
                    }
  
  if (SumD1>=p-1){
        VIC=1;
  }
  
  
     // Diagonale négative
  if ((j<6)&&(i>0)){
                while ((D2i!=0)&&(D2j!=6)){
                      D2i--;
                      D2j++;
                      if (JEU[D2i][D2j]==Joueur){
                                                 SumD2++;
                                                 }
                      else {
                           break;
                           }
                      }  
                }
  D2i=i;
  D2j=j;
                
  if ((j>0)&&(i<5)){
                    while ((D2i!=5)&&(D2j!=0)){
                          D2i++;
                          D2j--;
                          if (JEU[D2i][D2j]==Joueur){
                                                     SumD2++;
                                                     }
                          else{
                               break;
                               }
                          }
                    }
  
  if (SumD2>=p-1){
        VIC=1;
  }
  
  return VIC;
}

     
// Fonction prob avec récursivité
     
float prob(int JEU[6][7], int i, int j, int Joueur, int p, int compteur, int base, int coup_avance){
    
    float probabilite;
    int puissance;
    int win,loose;
    int col,lin;
    int col2,lin2;
    compteur++;      // nb de coup a l'avance (par2)
    puissance=compteur-1;
    
                      
    JEU[i][j]=Joueur;
    
    win=victoire2(JEU,i,j,Joueur,p);
    
    if (win==1){
        probabilite=(1);
        probabilite=probabilite/pow(base,puissance);
        }
        
    else if (compteur<=coup_avance){
         probabilite=0;
         
         for(col=0; col<=6; col++){
             lin=bas_colonne(JEU,col);
             if (lin!=512){
                                               Joueur=-Joueur; // joueur adversaire (humain)
                                               JEU[lin][col]=Joueur;                                
                                               loose=victoire2(JEU,lin,col,Joueur,p); // victoire de l'adversaire?
                                              
                                              if (loose==1){
                                                           probabilite=(-1);
                                                           probabilite=probabilite/(pow(base,puissance));
                                                           JEU[lin][col]=0;
                                                           break;
                                                           }
                                               else {
                                                    
                                                    Joueur=-Joueur; // joueur = ordi
                                                    for(col2=0; col2<=6; col2++){
                                                        lin2=bas_colonne(JEU,col2);
                                                        if (lin2!=512){ 
                                                            probabilite=probabilite+prob(JEU,lin2,col2,Joueur,p,compteur,base,coup_avance);
                                                            }
                                                        }
                                                    }
                                               JEU[lin][col]=0;
                                                }
             }
              
         }
         
         else{
              probabilite=0; // si compteur > coup_avance
              }
            
         JEU[i][j]=0; 
         
         
         
         return probabilite;  
         }
         
// Fonction coup comp1

void coup_comp1(int JEU[6][7],int Joueur,int i_j[2], int n, int feedback){
     Color(12,0);
     if (feedback!='1') printf(" Thinking");
     Color(15,0);
     if (feedback=='1') printf("\n   ANALYSE DU JEU \n");
     int j_coup,i_coup;
     int i,j;
     float proba;
     float proba_max=-9999999;
     int nb_colonnes,base,nb_coup_avance;
     nb_colonnes=nb_colonnes_pleines(JEU);
     base=(7-nb_colonnes)*(7-nb_colonnes);
     
     // détermination nb de coup a l'avance
     nb_coup_avance=3;


                            for(j=0; j<=6; j++){
                                            i=bas_colonne(JEU,j);
                                            if (i!=512){
                                                   proba=prob(JEU,i,j,Joueur,4,0,base,nb_coup_avance);
                                                   if (feedback=='1') printf("\n proba col %d  =  %f",j+1,proba);
                                                   if (proba>proba_max){
                                                              j_coup=j;
                                                              i_coup=i;
                                                              proba_max=proba;
                                                              }
                                                   }
                            }

     JEU[i_coup][j_coup]=Joueur;
     i_j[0]=i_coup;
     i_j[1]=j_coup;
     if (feedback=='1') printf("\n\n DECISION DE L'ORDINATEUR : colonne %d\n",j_coup+1);
     if (feedback=='1') getch();

}

// fonction nb de colonnes pleines, retourne le nb de colonnes pleines

int nb_colonnes_pleines(int JEU[6][7]){
    int colonne;
    int sum=0;
 for    (colonne=0;colonne<=6;colonne++){
        if (JEU[0][colonne]!=0){
                    sum++;
                    }
        }
        
    return sum;
}

// fonction bas_colonne , input jeu+colonnes return ligne corespondante si colonne plein return 512

int bas_colonne(int JEU[6][7],int colonnes){
    int ligne=5;
    if (JEU[0][colonnes]!=0){
                             ligne=512;
                             }
    else {
        while ((ligne>=1)&&(JEU[ligne][colonnes]!=0)) {                    
                     ligne--;                 
                     }
    }
    return ligne;
    
}



void Color(int couleurDuTexte,int couleurDeFond) // fonction d'affichage de couleurs
{
        HANDLE H=GetStdHandle(STD_OUTPUT_HANDLE);
        SetConsoleTextAttribute(H,couleurDeFond*16+couleurDuTexte);
}
//#0 : Noir 
//#1 : Bleu foncé 
//#2 : Vert foncé 
//#3 : Turquoise 
//#4 : Rouge foncé 
//#5 : Violet 
//6 : Vert caca d'oie 
//7 : Gris clair 
//8 : Gris foncé 
//9 : Bleu fluo 
//10 : Vert fluo 
//11 : Turquoise 
//12 : Rouge fluo 
//13 : Violet 2 
//14 : Jaune 
//15 : Blanc 



// fonction IA_1    verifie si no_joueur peut aligné p(nombre de jetton) en 1 coup, si oui retourne colonne sinon 512
int IA_1(int JEU[6][7],int no_joueur, int p){
    int j_win,i,j,VIC;
    for(j=0; j<=6; j++){
                    i=bas_colonne(JEU,j);
                    if (i!=512){
                           JEU[i][j]=no_joueur;
                           VIC=victoire2(JEU,i,j,no_joueur,p);
                           if (VIC==1){
                                      j_win=j;
                                      }
                           JEU[i][j]=0;
                           }
                    if (VIC==1) break;
    }
    if (VIC!=1){
                j_win=512;  //valeur 
                }
    return j_win;
}



// fonction détermination du nombre de coup à l'avance


int coup_avance(int n,int JEU[6][7]){
    // n = nombre de coup joué
    // paire = 1 pour fonction prob et 2 ppour min_max
    // affichage = 1 si on veut afficher en meme temps    
    
    int nb_colonnes,nb_coup_avance;
    nb_colonnes=nb_colonnes_pleines(JEU);
    
    
     nb_coup_avance=6;
     int pas_agmentation=3;
     int debut_augmentation=5;
     
     if (n>=debut_augmentation){
                nb_coup_avance=nb_coup_avance+(n-debut_augmentation)/pas_agmentation;
                }

     if (nb_colonnes!=0){
                         nb_coup_avance=nb_coup_avance+nb_colonnes;
                         }
     
     return nb_coup_avance;
}

// evalue la grille selon un joueur et retourne iun score

int evaluation(int JEU[6][7],int joueur,int debut){
    int i,j,vic;
    int pointage=0;
    for(j=0; j<=6; j++){
             for(i=5; i>=0; i--){
                      if (JEU[i][j]==0){
                                        JEU[i][j]=joueur;
                                        vic=victoire2(JEU,i,j,joueur,4);
                                        if (vic==1){
                                                    pointage++;
                                                    // pair & impaire
                                                    if ((joueur==debut)&(i==5|i==3|i==1)){                                                                       
                                                                       pointage=pointage+4;
                                                                       JEU[i][j]=0;
                                                                       break; // fin de l'évaluation de la colonne
                                                                       }
                                                    else if ((joueur!=debut)&(i==4|i==2|i==0)){
                                                         pointage=pointage+4;
                                                         JEU[i][j]=0;
                                                         break; // fin de l'évaluation de la colonne
                                                         }
                                                    }
                                        JEU[i][j]=-joueur;
                                        vic=victoire2(JEU,i,j,-joueur,4);
                                        if (vic==1){
                                                    pointage--;
                                                    // pair & impaire
                                                    if ((-joueur==debut)&(i==5|i==3|i==1)){                                                                       
                                                                       pointage=pointage-4;
                                                                       JEU[i][j]=0;
                                                                       break; // fin de l'évaluation de la colonne
                                                                       }
                                                    else if ((-joueur!=debut)&(i==4|i==2|i==0)){
                                                         pointage=pointage-4;
                                                         JEU[i][j]=0;
                                                         break; // fin de l'évaluation de la colonne
                                                         }
                                                    }            
                                        JEU[i][j]=0;
                                        }
                                             
             }
    
    }
    
    return pointage;
}


// FONCTION Alpha_beta (inversé : commence par un min)

int Alpha_beta(int JEU[6][7], int Joueur, int p, int coup_avance,int debut, int alpha, int beta){
    
    int vic;
    int valeur=0;
    int i,j;
    
    for(j=0; j<=6; j++){
           i=bas_colonne(JEU,j);
           if (i!=512){
                       JEU[i][j]=Joueur;
                       valeur=victoire2(JEU,i,j,Joueur,4);
                       if (valeur==1){
                                      JEU[i][j]=0;
                                      alpha=-1000;
                                      break;
                                      }
                       
                       if (valeur==0){ 

                               if (coup_avance<=0){
                                                   valeur=-evaluation(JEU,Joueur,debut);               
                                                   }
                               else {
                                      valeur=-Alpha_beta(JEU,-Joueur,p,coup_avance-1,debut,-beta,-alpha);
                                      }
                              
                              }
                              
                      if(valeur<=beta){
                                      //printf("beta cut\n");
                                      JEU[i][j]=0;
                                      alpha=beta;
                                      break;
                                      }
                          
                      if(valeur<alpha){
                                      alpha=valeur;
                                      }
                      JEU[i][j]=0;
                        }
            } 
    return alpha;
}



// FONCTION Alpha_beta2 (inversé : commence par un min) sans fonction évaluation

int Alpha_beta2(int JEU[6][7], int Joueur, int p, int coup_avance,int debut, int alpha, int beta){
    
    int vic;
    int valeur=0;
    int i,j;
    
    for(j=0; j<=6; j++){
           i=bas_colonne(JEU,j);
           if (i!=512){
                       JEU[i][j]=Joueur;
                       valeur=victoire2(JEU,i,j,Joueur,4);
                       if (valeur==1){
                                      JEU[i][j]=0;
                                      alpha=-1000;
                                      break;
                                      }
                       
                       if ((valeur==0)&(coup_avance>0)){ 
                                      valeur=-Alpha_beta2(JEU,-Joueur,p,coup_avance-1,debut,-beta,-alpha);
                                      }
                              
                      if(valeur<=beta){
                                      JEU[i][j]=0;
                                      alpha=beta;
                                      break;
                                      }
                          
                      if(valeur<alpha){
                                      alpha=valeur;
                                      }
                      JEU[i][j]=0;
                        }
            } 
    return alpha;
}


// FONCTION coup_comp3

void coup_comp3(int JEU[6][7], int Joueur, int p, int i_j[2], int n, int debut, int feedback, int niveau, int algo){
    // p= puissance (4)
    // Joueur = no du joueur (99)
    // i_j = position du coup (=sortie)
    // n= nb de coups joués
    
    Color(12,0);
    if (feedback!='1') printf(" Thinking");
    Color(15,0);
    
    
    int nb_colonnes,coup_avance_min_max,coup_avance_prob,coup_avance_sol_exacte;
    
    nb_colonnes=nb_colonnes_pleines(JEU);
    
    if (feedback=='1') printf("\n Nombre de colonnes pleines = %d\n",nb_colonnes);
    if (feedback=='1') printf(" Nombre de coups joues = %d\n",n);
     
     // détermination nb de coup a l'avance
     coup_avance_min_max=coup_avance(n,JEU)+niveau*2-2;
     int coup_restant;
     coup_restant=42-n;
     if (algo==4) {
                  coup_avance_min_max=coup_avance_min_max+nb_colonnes;
                  if (coup_restant<=25) coup_avance_min_max=coup_restant;
                  }
     if ((niveau==3)&(coup_restant<=25)) coup_avance_min_max=coup_restant;
     coup_avance_prob=4;
     
     if (feedback=='1') printf(" Nombre de coups a avance MIN_MAX regardes = %d\n",coup_avance_min_max);
     if (feedback=='1') printf(" Nombre de coups a avance PROBA regardes = %d\n",coup_avance_prob);
     
     // partie alogorithme avec max initial
     
    int best=-999999;  // - infini idéalement
    int meilleur_colonne,vic;
    int valeur=0;
    int i,j,j_coup;
    int r1_2;
    int test_autoblocage;
    
         // pour proba
    float proba_j,proba_meilleur_colonne;
    int base;
    base=(7-nb_colonnes)*(7-nb_colonnes);
    
    // solution gagnante?
      

         if (feedback=='1') printf("\n Exploring the possibility tree\n");
         
         // max initial
        for(j=0; j<=6; j++){
               i=bas_colonne(JEU,j);
               if (i!=512){
                           JEU[i][j]=Joueur;
                           vic=victoire2(JEU,i,j,Joueur,4);   
                           if (vic==1){
                              meilleur_colonne=j;
                              valeur=2000;
                              }
                  
                           else {
                                if (niveau==3){
                                               if (coup_restant<=25) valeur=Alpha_beta2(JEU,-Joueur,p,coup_avance_min_max-1,debut,99999,-99999);
                                               else if(coup_restant>25) valeur=Alpha_beta(JEU,-Joueur,p,coup_avance_min_max-1,debut,99999,-99999);
                                               }
                                else{
                                      if (algo==1) valeur=Alpha_beta(JEU,-Joueur,p,coup_avance_min_max-1,debut,99999,-99999);  
                                      else if (algo==2) valeur=Min(JEU,-Joueur,p,coup_avance_min_max-1,debut);
                                      else if (algo==3) valeur=Nega_max(JEU,-Joueur,p,coup_avance_min_max-1,debut);
                                      else if (algo==4) valeur=Alpha_beta2(JEU,-Joueur,p,coup_avance_min_max-1,debut,99999,-99999);
                                      }                          
                                  }
        
                          /*
                          affichage(JEU);
                          printf ("\n la valeur de la colonne %d =  %d",j+1,valeur);
                          sleep(100);
                          if (valeur==1) sleep(1000);
                          */
                          
                          
                          // vérifie si il va se détruire une ligne
                          test_autoblocage=IA_1(JEU,Joueur,4); 
                          if (test_autoblocage!=512){
                                                     valeur=valeur-1;
                                                     }
                          // avantage le centre
                          if (j==3){
                                    valeur++;
                                    }
    
                                            
                          if (feedback=='1') printf ("\n valeur col no %d =  %d",j+1,valeur);
                          
                          JEU[i][j]=0;
                          if(valeur>best){
                                          best=valeur;
                                          meilleur_colonne=j;
                                          proba_meilleur_colonne=prob(JEU,i,meilleur_colonne,Joueur,4,0,base,coup_avance_prob);
                                          // ajustement avantage colonne centrale
                                          if (j==3){
                                                    proba_meilleur_colonne=proba_meilleur_colonne+0.5;
                                                    }
                                          if (feedback=='1') printf("\n   prob col no %d = %f\n",meilleur_colonne+1,proba_meilleur_colonne);
                                          }
                          else if (valeur==best){
                               
                                      proba_j=prob(JEU,i,j,Joueur,4,0,base,coup_avance_prob);
                                      // ajustement avantage colonne centrale
                                          if (j==3){
                                                    proba_j=proba_j+0.5;
                                                    }
                                      if (feedback=='1') printf("\n   prob col no %d = %f\n",j+1,proba_j);
    
                                      if (proba_j>proba_meilleur_colonne){
                                                                  meilleur_colonne=j;
                                                                  proba_meilleur_colonne=proba_j;
                                                                  }
                           else if (feedback=='1') printf("\n");
    
                          
                               }
                          
                          }
                }
    j_coup=meilleur_colonne;

    int i_coup;
    i_coup=bas_colonne(JEU,j_coup);
    
    JEU[i_coup][j_coup]=Joueur;
    i_j[0]=i_coup;
    i_j[1]=j_coup;
    if (feedback=='1') printf("\n\n DECISION DE L'ORDINATEUR : colonne %d\n",j_coup+1);
    //sleep(2000);
    if (feedback=='1') getch();
}


// Fonction comp vs comp

void comp_v_comp(){
     int JEU[6][7];
     int i_j[2];
      
    
    int Joueur;
    int VIC;
    int n;
    int ok='1';
    int debut=1;
    int feedback=0;
    
    while (ok=='1'){
    ini_jeux(JEU);
    VIC=0;
    n=0;
    int hero1,hero2;
    
    system("cls");
      Color(10,0);
      printf("\n\n 1 : Young Padawan (Prob) \n");
      Color(2,0);
      printf("\n 2 : Jedi Knight (Alpha Beta)\n");
      Color(14,0);
      printf("\n 3 : Jedi Master (Alpha Beta +2)\n");
      Color(12,0);
      printf("\n 4 : Sith Lord (Alpha Beta +4 & Alpha Beta II)\n");
      Color(15,0);
      printf("\n 5 : Min Max \n");
      Color(15,0);
      printf("\n 6 : Nega Max \n");
      Color(15,0);
      printf("\n 7 : Alpha Beta II +6\n");
      Color(9,0);
      printf("\n  Player 1 choose your Hero :\n");
      Color(15,0);

      do{
         hero1=(char)getch();
         }while((hero1!='1')&(hero1!='2')&(hero1!='3')&(hero1!='4')&(hero1!='5')&(hero1!='6')&(hero1!='7')&(hero1!='8')); 
      
      Color(12,0);   
      printf("\n  Player 99 choose your Hero :\n");
      Color(15,0); 
      do{
         hero2=(char)getch();
         }while((hero2!='1')&(hero2!='2')&(hero2!='3')&(hero2!='4')&(hero2!='5')&(hero2!='6')&(hero2!='7')&(hero2!='8'));
         
         system("cls");
      printf("\n\n Feedback from computer\n\n");
      printf("\n 1 : Yes  \n");
      printf("\n 2 : no \n");
      
     int feedback;
      do{
         feedback=(char)getch();
         }while((feedback!='1')&(feedback!='2')); 
    
    while ((VIC==0)&(n!=42)) {
               Joueur=1;
               affichage(JEU);
               Color(9,0);
               printf("Player 1 to play   ");
               
               if (hero1=='1') coup_comp1(JEU,Joueur,i_j,n,feedback);
                  else if (hero1=='2') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,1,1);
                  else if (hero1=='3') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,2,1);
                  else if (hero1=='4') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,3,1);
                  else if (hero1=='5') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,1,2);
                  else if (hero1=='6') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,1,3);
                  else if (hero1=='7') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,4,4);
               
               
               Color(15,0);
               n++;
               affichage(JEU);
               sleep(500);

               VIC=victoire2(JEU,i_j[0],i_j[1],Joueur,4);
               if (VIC==1) break;
               
               Joueur=-1;
               Color(12,0);
               printf("Player 99 to play   ");
               
               
               if (hero2=='1') coup_comp1(JEU,Joueur,i_j,n,feedback);
                  else if (hero2=='2') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,1,1);
                  else if (hero2=='3') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,2,1);
                  else if (hero2=='4') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,3,1);
                  else if (hero2=='5') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,1,2);
                  else if (hero2=='6') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,1,3);
                  else if (hero2=='7') coup_comp3(JEU,Joueur,4,i_j, n,debut,feedback,4,4);
               
               
               Color(15,0);
               n++;
               affichage(JEU);
               sleep(500);

               VIC=victoire2(JEU,i_j[0],i_j[1],Joueur,4);
               if (VIC==1) break;

      }
      

      
    affichage(JEU);
    if (n==42) printf("DRAW!\n",Joueur);
    if (Joueur==1) Color(9,0);
    if (Joueur==-1) Color(12,0);
    if (n<42) {
         if (Joueur==1) {
                  if (hero1=='1') printf("\a\a Young Padwan (PLAYER 1) WIN THE GAME!\n");
                  else if (hero1=='2') printf("\a\a Jedi Knight (PLAYER 1) WIN THE GAME!\n");
                  else if (hero1=='3') printf("\a\a Jedi Master (PLAYER 1) WIN THE GAME!\n");
                  else if (hero1=='4') printf("\a\a Sith Lord (PLAYER 1) WIN THE GAME!\n");
                  else if (hero1=='5') printf("\a\a Min Max (PLAYER 1) WIN THE GAME!\n");
                  else if (hero1=='6') printf("\a\a Nega Max(PLAYER 1) WIN THE GAME!\n");
                  else if (hero1=='7') printf("\a\a Alpha Beta II (PLAYER 1) WIN THE GAME!\n");
                        }
         if (Joueur==-1) {
                  if (hero2=='1') printf("\a\a Young Padwan (PLAYER 99) WIN THE GAME!\n");
                  else if (hero2=='2') printf("\a\a Jedi Knight (PLAYER 99) WIN THE GAME!\n");
                  else if (hero2=='3') printf("\a\a Jedi Master (PLAYER 99) WIN THE GAME!\n");
                  else if (hero2=='4') printf("\a\a Sith Lord (PLAYER 99) WIN THE GAME!\n");
                  else if (hero2=='5') printf("\a\a Min Max (PLAYER 99) WIN THE GAME!\n");
                  else if (hero2=='6') printf("\a\a Nega Max(PLAYER 99) WIN THE GAME!\n");
                  else if (hero2=='7') printf("\a\a Alpha Beta II (PLAYER 99) WIN THE GAME!\n");
                        }
         }
    Color(15,0);
    
     printf("\n Rematch ?\n");
      printf("\n 0 : No \n");
      printf("\n 1 : Yes  \n");
      
      do{
         ok=(char)getch();
         }while((ok!='1')&(ok!='0')); 
    
     }
}






// FONCTION Max

int Max(int JEU[6][7], int Joueur, int p, int coup_avance,int debut){
    
    
    int best=-99999;  // - infini idéalement
    int vic;
    int valeur=0;
    int i,j;
    
    for(j=0; j<=6; j++){
           i=bas_colonne(JEU,j);
           if (i!=512){
                       JEU[i][j]=-1;
                       valeur=victoire2(JEU,i,j,-1,4); 
                       if (valeur==1){
                                      JEU[i][j]=0;
                                      best=1000;
                                      break;
                                      }
                       
                       if (valeur==0){

                               if (coup_avance<=0){ 
                                                   valeur=evaluation(JEU,-1,debut);                
                                                   }
                               else {
                                      valeur=Min(JEU,1,p,coup_avance-1,debut);
                                      }
                              }
                              

                      //affichage(JEU);
                      //printf("valeur = %d",valeur);
                      //sleep(100);
                      //if (valeur==1) sleep(1000); 



                      if(valeur>best){
                                      best=valeur;
                                      }
                      JEU[i][j]=0;
                        }
            }
    
           
    return best;
}


// FONCTION Min

int Min(int JEU[6][7], int Joueur, int p, int coup_avance,int debut){
    
    //printf("\n fonction min");
    int best=99999;  // + infini idéalement
    int vic;
    int valeur=0;
    int i,j;
    
    for(j=0; j<=6; j++){
           i=bas_colonne(JEU,j);
           if (i!=512){
                       JEU[i][j]=1;
                       valeur=-victoire2(JEU,i,j,1,4);
                       if (valeur==-1){
                                      JEU[i][j]=0;
                                      best=-1000;
                                      break;
                                      }
                       
                       if (valeur==0){ 

                               if (coup_avance<=0){
                                                   valeur=-evaluation(JEU,1,debut);               
                                                   }
                               else {
                                      valeur=Max(JEU,-1,p,coup_avance-1,debut);
                                      }
                              
                              }
                      

                      //affichage(JEU);
                      //printf("valeur = %d",valeur);
                      //sleep(100);
                      //if (valeur==1) sleep(1000);

                          
                      if(valeur<best){
                                      best=valeur;
                                      }

                      JEU[i][j]=0;
                        }
            } 

    return best;
}

int random2(){
    int nb_alea;
    srand (time (NULL)); 
    nb_alea = (rand() % 2); 
    
    return nb_alea;
    
}


// FONCTION Nega_max (inversé : commence par un min)

int Nega_max(int JEU[6][7], int Joueur, int p, int coup_avance,int debut){
    
    int best=99999;  // + infini idéalement
    int vic;
    int valeur=0;
    int i,j;
    
    for(j=0; j<=6; j++){
           i=bas_colonne(JEU,j);
           if (i!=512){
                       JEU[i][j]=Joueur;
                       valeur=victoire2(JEU,i,j,Joueur,4);
                       if (valeur==1){
                                      JEU[i][j]=0;
                                      best=-1000;
                                      break;
                                      }
                       
                       if (valeur==0){ 

                               if (coup_avance<=0){
                                                   valeur=-evaluation(JEU,Joueur,debut);               
                                                   }
                               else {
                                      valeur=-Nega_max(JEU,-Joueur,p,coup_avance-1,debut);
                                      }
                              
                              }
                          
                      if(valeur<best){
                                      best=valeur;
                                      }
                      JEU[i][j]=0;
                        }
            } 
    return best;
}


