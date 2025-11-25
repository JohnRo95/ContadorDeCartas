import random

# Diccionario de valores de las cartas para el puntaje del juego
valores_cartas_juego = {
    '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '10': 10,
    'J': 10, 'Q': 10, 'K': 10, 'A': 11
}

# Diccionario de valores para el conteo de cartas (sistema Hi-Lo)
valores_conteo = {
    '2': 1, '3': 1, '4': 1, '5': 1, '6': 1,
    '7': 0, '8': 0, '9': 0,
    '10': -1, 'J': -1, 'Q': -1, 'K': -1, 'A': -1
}

def crear_barajas(num_barajas=2):
    """Crea y baraja un mazo con el número de barajas especificado."""
    palos = ['Corazones', 'Diamantes', 'Tréboles', 'Picas']
    cartas = list(valores_cartas_juego.keys())
    baraja_completa = []
    for _ in range(num_barajas):
        for palo in palos:
            for carta in cartas:
                baraja_completa.append({'carta': carta, 'palo': palo})
    random.shuffle(baraja_completa)
    return baraja_completa

def calcular_valor_mano(mano):
    """Calcula el valor de una mano de BlackJack."""
    valor = 0
    num_ases = 0
    for carta in mano:
        valor += valores_cartas_juego[carta['carta']]
        if carta['carta'] == 'A':
            num_ases += 1
    
    while valor > 21 and num_ases > 0:
        valor -= 10
        num_ases -= 1
    return valor

def repartir_cartas_iniciales(baraja, conteo_actual):
    """Reparte las cartas iniciales y actualiza el conteo."""
    if len(baraja) < 4:
        return None, None, conteo_actual, "No hay suficientes cartas para una nueva mano."
    
    mano_jugador = [baraja.pop(), baraja.pop()]
    mano_crupier = [baraja.pop(), baraja.pop()]

    # Actualizar el conteo con las cartas iniciales
    for carta in mano_jugador:
        conteo_actual += valores_conteo[carta['carta']]
    conteo_actual += valores_conteo[mano_crupier[0]['carta']]

    return mano_jugador, mano_crupier, conteo_actual, None

def jugar_ronda(baraja, conteo_actual, victorias, saldo):
    """Juega una ronda completa de BlackJack y actualiza el contador de victorias y el saldo."""
    
    apuesta_base = 10
    apuesta = apuesta_base

    # Calcular el conteo real y la recomendación de Kelly
    barajas_restantes = len(baraja) / 52.0
    conteo_real = conteo_actual / barajas_restantes if barajas_restantes > 0 else 0
    
    print("\n" + "="*40)
    print("Iniciando una nueva ronda...")
    print(f"Saldo actual: ${saldo}")
    print(f"**Conteo de la Baraja: {conteo_actual} | Barajas restantes: {barajas_restantes:.2f}**")
    print(f"**Conteo Real: {conteo_real:.2f}**")
    
    # Criterio de Kelly para ajustar la apuesta
    if conteo_real > 1:
        print("\n¡El conteo real es positivo! Es favorable para el jugador.")
        apuesta_sugerida = int(apuesta_base * (1 + conteo_real))
        print(f"Sugerencia de apuesta según Kelly: ${apuesta_sugerida}")
        try:
            apuesta_elegida = float(input(f"¿Cuánto quieres apostar? (Min. ${apuesta_base}): "))
            if apuesta_elegida >= apuesta_base:
                apuesta = apuesta_elegida
            else:
                print(f"Apuesta menor al mínimo. Se usará la apuesta base de ${apuesta_base}.")
        except ValueError:
            print(f"Entrada no válida. Se usará la apuesta base de ${apuesta_base}.")
    elif conteo_real < 0:
        print("\nEl conteo real es negativo. Es desfavorable.")
        print(f"Se recomienda apostar el mínimo: ${apuesta_base}.")
    
    if saldo < apuesta:
        print("\n¡Saldo insuficiente para la apuesta! Fin del juego.")
        return conteo_actual, "Fin del juego por saldo", victorias, saldo

    print(f"\nApostando: ${apuesta}")
    saldo -= apuesta

    mano_jugador, mano_crupier, conteo_actual, mensaje_fin = repartir_cartas_iniciales(baraja, conteo_actual)
    
    if mensaje_fin:
        print(f"Saldo restante: ${saldo}")
        return conteo_actual, mensaje_fin, victorias, saldo

    print("--------------------")
    print(f"Tu mano es: {[c['carta'] for c in mano_jugador]}")
    print(f"La mano visible del crupier es: {[mano_crupier[0]['carta']]}")
    
    # Detección de Blackjack al inicio de la ronda
    if calcular_valor_mano(mano_jugador) == 21:
        print("\n¡BLACKJACK! ¡Tienes 21 en la primera mano!")
        if calcular_valor_mano(mano_crupier) == 21:
            print("¡El crupier también tiene Blackjack! Es un empate.")
            saldo += apuesta
            return conteo_actual, "Ronda terminada", victorias, saldo
        else:
            print("Has ganado con Blackjack. ¡Recibes un pago de 1.5 veces tu apuesta!")
            victorias['jugador'] += 1
            saldo += apuesta * 2.5
            return conteo_actual, "Ronda terminada", victorias, saldo
    
    # Turno del jugador
    while True:
        valor_jugador = calcular_valor_mano(mano_jugador)
        valor_crupier_upcard = valores_cartas_juego[mano_crupier[0]['carta']]
        print(f"Tu valor actual es: {valor_jugador}")
        
        # Estrategia avanzada basada en el conteo real y la mano del crupier
        if valor_jugador <= 11:
            print("Sugerencia de estrategia: ¡Se recomienda pedir! Con una mano baja, el riesgo de pasarse es mínimo.")
        elif valor_jugador >= 12 and valor_jugador <= 16:
            if valor_crupier_upcard >= 7:
                if conteo_real > 1.5:
                    print("Sugerencia: Crupier con carta alta. ¡Plantarse para que se pase es una buena opción!")
                else:
                    print("Sugerencia: El crupier tiene una mano fuerte. Se recomienda pedir para mejorar tu puntaje.")
            else: # Crupier tiene una carta de 2 a 6
                if conteo_real < 0:
                    print("Sugerencia: Conteo negativo y crupier con carta baja. Se recomienda pedir, el crupier no se pasará fácilmente.")
                else:
                    print("Sugerencia: El crupier tiene una mano débil. ¡Se recomienda plantarse!")
        else: # valor_jugador >= 17
            print("Sugerencia de estrategia: ¡Se recomienda plantarse!")
            
        accion = input("¿Qué deseas hacer? 'pedir' (hit) o 'plantarse' (stand): ").lower()
        if accion == 'pedir':
            if not baraja:
                print("¡No hay más cartas en la baraja!")
                break
            nueva_carta = baraja.pop()
            mano_jugador.append(nueva_carta)
            conteo_actual += valores_conteo[nueva_carta['carta']]
            print(f"Has recibido un {nueva_carta['carta']}. Tu mano es: {[c['carta'] for c in mano_jugador]}")
            print(f"**Conteo actual de la baraja: {conteo_actual}**")
            
            valor_actualizado = calcular_valor_mano(mano_jugador)
            if valor_actualizado > 21:
                print("\n¡Te has pasado de 21! Has perdido.")
                victorias['crupier'] += 1
                return conteo_actual, "Ronda terminada", victorias, saldo
            elif valor_actualizado == 21:
                print("\n¡21! Te has plantado automáticamente.")
                break # Sale del bucle para pasar al turno del crupier
                
        elif accion == 'plantarse':
            break
        else:
            print("Opción no válida. Por favor, elige 'pedir' o 'plantarse'.")

    # Si el jugador no se pasó, es el turno del crupier
    valor_jugador = calcular_valor_mano(mano_jugador)
    if valor_jugador <= 21:
        # El crupier revela su segunda carta
        conteo_actual += valores_conteo[mano_crupier[1]['carta']]
        print(f"\n**Conteo actual de la baraja: {conteo_actual}**")
        print(f"Mano del crupier: {[c['carta'] for c in mano_crupier]}")
        
        valor_crupier = calcular_valor_mano(mano_crupier)
        while valor_crupier < 17 and baraja:
            nueva_carta = baraja.pop()
            mano_crupier.append(nueva_carta)
            conteo_actual += valores_conteo[nueva_carta['carta']]
            valor_crupier = calcular_valor_mano(mano_crupier)
            print(f"El crupier pide carta. Su mano es: {[c['carta'] for c in mano_crupier]}")
            print(f"**Conteo actual de la baraja: {conteo_actual}**")
        
        # Determinar al ganador y actualizar el saldo y contador
        print("\n--- Resultados de la Ronda ---")
        print(f"Tu mano: {[c['carta'] for c in mano_jugador]} (Valor: {valor_jugador})")
        print(f"Mano del crupier: {[c['carta'] for c in mano_crupier]} (Valor: {valor_crupier})")

        if valor_crupier > 21:
            print("\n¡El crupier se pasó de 2