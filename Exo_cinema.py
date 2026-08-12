# cinema
person_1 = str(input('Veuillez votre nom : '))
age_1 = int(input('Veuillez entrer votre âge : '))
wallet_1 = int(input('Veuillez entrer votre portefeuille : '))

# Prix ticket
ticket = 0
popcorn = False
popcorn_price = 1500
currency = "Ar"
adult_ticket = 5000
kid_ticket = 3000
if age_1 >= 18:
    ticket = adult_ticket
else:
    ticket = kid_ticket

popcorn_answer = input('Voulez-vous du popcorn ? ')
if popcorn_answer == 'oui':
    popcorn = True
else:
    popcorn = False

# programme
if wallet_1 > ticket:
    if popcorn:
        print(f"Votre addition est de : {ticket + popcorn_price} " f"{currency}")
        wallet_1 -= ticket + popcorn_price
        print(f"Votre solde est de : {wallet_1} " f"{currency}")
    else:
        print(f"Votre addition est de : {ticket} " f"{currency}")
        wallet_1 -= ticket
        print(f"Votre solde est de : {wallet_1} " f"{currency}")
else:
    print('Désolé votre solde est insuffisant !')
