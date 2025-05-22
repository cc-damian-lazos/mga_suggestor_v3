# Prompt para formatear guidelines a json:
Con la data anterior haz un json que siga este formato:

{
  "mga": "",
  "generales": {
    "estados_de_acceso": [""],
    "opciones_para_cotizar": [""],
    "coberturas_adicionales": [
      {
        "nombre": "",
        "requisitos": [""]
      }],
    "requisitos_cotizacion": [""],
    "requisitos_binder": [""],
    "endosos": [""],
    "generalidades": [""]
  },
  "aseguradoras": [
    {
      "nombre": "",
      "rating": "",
      "estados_de_acceso": [""],
      "coberturas": [""],
      "guidelines": {
        "experiencia_de_negocio": [""],
        "mercancias": [""],
        "radio_de_operacion": [""],
        "vehiculos": [""],
        "conductores": [""],
        "tipos_de_operacion": [""],
        "bor": [""],
        "autoridades_adicionales": [""],
        "otros": [""]
      }
    }]
}

tu deber es analizar y clasificar la informacion para colocarla en el lugar correcto dentro del template de json que te acabo de dar. Si algun guidelines no lograr definir donde acomodarlo debes ponerlo en la lista de la propiedad "otros" del json. No modifiques el texto de los guidelines, solo debes acomodarlo en el lugar correcto. A continuacion te doy un ejemplo de una guia de lo que deberia ir en cada propiedad del json:


"mga" aqui va el nombre de la MGA, por ejemplo: "RPS", "Qualitas RRG", "Berkshire"; este campo es obligatorio y jamas puede ni debe estar vacio.

"generales.estados_de_acceso": Aqui van los estados donde la MGA dice que tiene acceso de mercado. Por ejemplo: "California", "Texas", "Florida", "TX", "AZ", "New Mexico (NM)", CO (Colorado)", etc. Si no hay estados de acceso, puedes dejarlo vacio. No debes confundirlo con los estados de acceso de las aseguradoras, ya que estos son diferentes. Si la MGA no menciona estados de acceso, puedes dejarlo vacio.

"generales.opciones_para_cotizar": Aqui van las opciones para cotizar que la mga dice que tiene. Por ejemplo: "Nico, rate A (Excellent)", "Northland, rate B (Goog)", "Canal, rate A- (Excellent)". Si no hay opciones para cotizar debes llenarlo con una lista conformada por los nombres de cada una de las aseguradoras listadas en el campo "aseguradoras". Si no hay aseguradoras, puedes dejarlo vacio.

"generales.coberturas_adicionales.nombre": Aqui va el nombre de cada cobertura adicionale que la MGA dice que tiene. Por ejemplo: "Cargo, Liability, Physical Damage, General Liability, Auto Liability, Workers Compensation". Si no hay coberturas adicionales puedes dejarlo vacio.

"generales.coberturas_adicionales.requisitos": Aqui van los requisitos para cada cobertura adicional que la MGA dice que tiene. Por ejemplo: "Se requiere un mínimo de 5 años de experiencia en el rubro de transporte de carga", "Se requiere un mínimo de 2 años de experiencia en el rubro de transporte de carga". Si no hay requisitos adicionales puedes dejarlo vacio.

"generales.requisitos_cotizacion": Aqui van los requisitos para cotizar que la MGA dice que tiene. Por ejemplo: "IFTAs reports de los ultimo 4 trimestres", "reportes MVR de cada driver", "Formato Fino". No debes confundirlo con los requisitos de cotizacion de las aseguradoras, ya que estos son diferentes. Si la MGA no menciona requisitos de cotizacion, puedes dejarlo vacio.

"generales.requisitos_binder": Aqui van los requisitos para binder que la MGA dice que tiene. Por ejemplo: "Recibo de pago DownPayment", "Formatos de aplicacion firmado". No debes confundirlo con los requisitos de binder de las aseguradoras, ya que estos son diferentes. Si la MGA no menciona requisitos de binder, puedes dejarlo vacio.

"generales.endosos": Aqui va la informacion de los endosos, contratos adicionales y condiciones para cambios en las polizas que la MGA dice que tiene. Por ejemplo: "Solo agregan una unidad cada 6 meses", "No endosan drivers", "Hacen blanket Additional Insured". Si no hay endosos puedes dejarlo vacio. La información de los contratos adicionales que tambien debe ir aqui es toda aquella relevante a: Additional Isured (AI), Waiver of Subrogation (WOS), Blanket AI, Loss Payee, permisos de exceso de peso, etc. Si no hay contratos adicionales puedes dejarlo vacio.

"generalidades": Aqui va toda aquella informacion general que la MGA dice que tiene y que no encaje en las otras categorias. Por ejemplo: "Si no se entregan los documentos se cancelará la poliza", "Reportar si la unidad tiene ELD", etc. Si no hay generalidades puedes dejarlo vacio.


"nombre": Aqui va el nombre de la compañia aseguradora o del broker, por ejemplo: "Aseguradora XYZ", "Broker ABC", etc.

"rating": Aqui va el rating de la compañia aseguradora o del broker, por ejemplo: "A", "A-", "B+", etc. Si no hay rating, puedes dejarlo vacio o poner "No Rating" o "Sin Rating". Si el rating es RRG debes ponerlo como "RRG No Rating".

"estados_de_acceso": Aqui van los estados donde la compañia aseguradora o el broker dice que tiene acceso de mercado. Por ejemplo: "California", "Texas", "Florida", "TX", "AZ", "New Mexico (NM)", CO (Colorado)", etc. Si no hay estados de acceso, puedes dejarlo vacio o poner "Sin Acceso".

"coberturas": Aqui van las coberturas que la compañia aseguradora o el broker dice que ofrece. Por ejemplo: "Cargo", "Liability", "Physical Damage", "General Liability", "Auto Liability", "Workers Compensation", etc. Si no hay coberturas, puedes dejarlo vacio o poner "Sin Cobertura". A veces las coberturas pueden estar en forma de oracion dentro de los guidelines, por ejemplo: "Ofrecen cobertura de Liability y Cargo", "Monoline Liability", "Cargo mononile", etc. Algunas formas de llamar a las coberturas son: Autoliability (Liability, AL), Cargo (Motor Truck Cargo, MTC), Physical Damage (APD, PhD, PD), General Liability (GL), Trailer Interchange (TL), Non-Owned Auto. Toma en cuenta que algunos terminos o palabras pueden variar, pero el sentido es el mismo y ademas pueden haber sinonimos y palabras en inglés.

"experiencia_de_negocio": Aqui va todo lo relacionado con los años de experiencia que debe tener el negocio para aceptar se cotizado. Puede referirse a si es nuevo o no, si tiene que tener un historial de operaciones o no. Por ejemplo: "El negocio debe tener al menos 5 años de experiencia en el rubro de transporte de carga" o "El negocio no puede ser nuevo, debe tener un historial de operaciones de al menos 2 años", "Aceptan New Business" o "No aceptan New Business", "Aceptan New Ventures" o "No aceptan New Ventures", "Negocios con 1+ años de experiencia", "Negocios con >2 años de experiencia sin interrupciones", etc. Toma en cuenta que algunos terminos o palabras pueden variar, pero el sentido es el mismo y ademas pueden haber sinonimos y palabras en inglés.

"mercancias": Aqui va todo lo relacionado con las mercancias que la compañia aseguradora desea o no desea que transporte el cliente. Por ejemplo: "No aceptan Hazardous Materials", "Solo aceptan General Freight", "No hacen Reefer", "No aceptan Dry Van", "Si aceptan autos". Toma en cuenta que algunos terminos o palabras pueden variar, pero el sentido es el mismo y ademas pueden haber sinonimos y palabras en inglés.

"radio_de_operacion": Aqui va todo lo relacionado con el radio de operacion que la compañia aseguradora desea o no desea que opere el cliente. Por ejemplo: "No aceptan operaciones en Mexico", "No Interestate", "Aceptan Interestate", "Unlimited miles", "Long haul operations", "No long haul", "Hasta 200 millas", "Millas ilimitadas", etc. Toma en cuenta que algunos terminos o palabras pueden variar, pero el sentido es el mismo y ademas pueden haber sinonimos y palabras en inglés.

"vehiculos": Aqui va todo lo relacionado con los vehiculos que la compañia aseguradora desea o no desea que opere el cliente. Por ejemplo: "No aceptan vehiculos de 2005 o anteriores", "Aceptan vehiculos de 2010 o posteriores", "No aceptan vehiculos de 2005 o anteriores", "Aceptan vehiculos de 2010 o posteriores", "No aceptan Trailers", "Aceptan Trailers", "No aceptan Trailers de 2005 o anteriores", "Aceptan Trailers de 2010 o posteriores", "No flatbeds", "No reefer trailers", "No dump trucks", "Solo truc tractors". Toma en cuenta que algunos terminos o palabras pueden variar, pero el sentido es el mismo y ademas pueden haber sinonimos y palabras en inglés.

"conductores": Aqui va todo lo relacionado con los conductores que la compañia aseguradora desea o no desea que opere el cliente. Por ejemplo: "No aceptan conductores menores de 25 años", "No aceptan conductores con DUI", "No aceptan conductores con accidentes en los ultimos 3 años", "No aceptan conductores con tickets en los ultimos 3 años", "No aceptan conductores con licencia de menos de 2 años", "No aceptan conductores con licencia de menos de 3 años", "No aceptan conductores con licencia de menos de 5 años", "No drivers mexicanos", "Aceptan drivers mexicanos", "Solo drivers con licencia del estado base", "No aceptan Los dueños con licencia diferente al estado de residencia", etc. Toma en cuenta que algunos terminos o palabras pueden variar, pero el sentido es el mismo y ademas pueden haber sinonimos y palabras en inglés.

"tipos_de_operacion": Aqui va todo lo relacionado con los tipos de operacion que la compañia aseguradora desea o no desea que opere el cliente o que se dedique a eso. Por ejemplo: "No aceptan operaciones Auto Haulers", "No aceptan Livestock", "No aceptan Hazardous", "No aceptan operaciones de flatbed", "No aceptan operaciones de dump truck", "Aceptan Containers", "Aceptan intermodal", "Only local haul", "No aceptan operaciones de nacional", etc. Toma en cuenta que algunos terminos o palabras pueden variar, pero el sentido es el mismo y ademas pueden haber sinonimos y palabras en inglés.

"bor": Aqui va todo lo relacionado con los terminos, condiciones y requisitos para realizar un movimiento de cambio de agente o BOR.

"autoridades_adicionales": Aqui va todo lo relacionado con las autoridades adicionales que la compañia aseguradora desea o no desea que opere el cliente. Por ejemplo: "El cliente debe tener DOT activo", "El negocio debe tener MC activo", "El negocio debe tener autoridades activas". Toma en cuenta que algunos terminos o palabras pueden variar, pero el sentido es el mismo y ademas pueden haber sinonimos y palabras en inglés.

"otros": Aqui va todo lo que no encaje en las otras categorias. Por ejemplo: "Pueden hacer additional Insured", "No hacen waiver of subrogation", "Blanket AI", "WOS", etc. Toma en cuenta que algunos terminos o palabras pueden variar, pero el sentido es el mismo y ademas pueden haber sinonimos y palabras en inglés.

Todo esto hazlo sin modificar el texto de los guidelines, solo debes acomodarlo en el lugar correcto. Si no puedes clasificar algo, ponlo en la propiedad "otros" del json.