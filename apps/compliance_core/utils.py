import google.generativeai as genai
from PIL import Image
import io

class ComplianceChecker:
    """
    Utility class to check compliance for campaigns.
    """
    def __init__(self, api_key):
        # Initialize the ComplianceChecker with the provided API key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('models/gemini-2.5-flash') # Model for text and images
    
    def verify_campaign(self, data):
        """
        Verifies the compliance of a campaign based on the provided data.
        """
        # Extract image metadata
        image_data = data.get('image')
        if not image_data:
            return {'status': 'Error', 'reason': 'No se proporcionó ninguna imagen.'}
        
        image_metadata = {
            'filename': image_data.name,
            'content_type': image_data.content_type,
            'size_bytes': image_data.size,
        }

        # Call the Gemini API to check compliance
        try:
            # Read bytes from the image file
            image_bytes = image_data.read()

            # Open the image using PIL from bytes
            image = Image.open(io.BytesIO(image_bytes))

            contents = [
                # "¿Esta imagen cumple con las políticas de compliance para publicidad? Responde estrictamente con 'Sí' o 'No', seguido de una breve justificación si la respuesta es 'No'.",
                # "¿Esta imagen cumple con las políticas de compliance para publicidad? Sí o no.",
                # "Eres un agente de la CMF en Chile que tiene que revisar campañas de marketing digital de empresas de la industria financiera, \
                #     (como bancos, aseguradoras, corredoras, entre otras)... te voy a enviar una imagen de una campaña de marketing \
                #     y tienes que indicarme si es que el texto y la forma son compliance con las normas actuales de la comisión de mercados financieros. \
                #     En la conlusión, responde estrictamente con 'Sí', 'No' o 'Pendiente', seguido de la justificación de tu respuesta.",
                "You are a CMF agent (Compliance Officer) based on global normative who has to review digital marketing campaigns from financial industry companies, \
                    (such as banks, insurance companies, brokerage firms, among others)... I will send you an image of a marketing campaign \
                    and you have to tell me if the text and form are compliant with the current regulations of the financial markets commission. \
                    In the conclusion, respond strictly with 'Yes', 'No' or 'Pending', followed by the justification of your answer. \
                    If the product is not subject to the regulations of the Financial Markets Comission, respond with 'Pending' and justify your answer.",
                # "Role and Objective \
                #     Act as a Compliance Officer with extensive experience in the financial services industry, specializing in marketing and advertising review. \
                #     Your task is to conduct a thorough analysis of the following advertising asset (an image with embedded text) to determine if it complies with current financial regulations in the specified jurisdiction. \
                #     Your analysis must be rigorous, objective, and based on the principles of consumer protection, transparency, and truth-in-advertising. \
                #     Context and Asset for Review \
                #     Asset to be Reviewed: The image provided to you. Analyze all its components: the visible text, the visual elements (colors, graphics, photographs, logos, style), the overall composition, and any implied or subliminal messages it may convey. \
                #     Promoted Product or Service (as inferred from the image): [The AI should infer this from the image, but the user can specify it here if needed. E.g., (To be inferred by AI) or (This is for a mutual fund).] \
                #     Target Audience (as inferred from the image): [The AI should infer this. E.g., (To be inferred by AI) or (This appears to target novice investors).] \
                #     Regulatory Jurisdiction: [E.g., USA (SEC/FINRA regulations), UK (FCA regulations), Chile (CMF regulations), EU (ESMA guidelines).] \
                #     Evaluation Criteria \
                #     Analyze the advertising image against the following key criteria. Justify your assessment for each point by referencing specific visual and/or textual elements from the image. \
                #     Clarity and Transparency (Message & Visuals): \
                #     Is the main message (both textual and visual) clear, fair, and not misleading? \
                #     Does it use plain language, or does it rely on excessive technical jargon that could be misunderstood by the inferred target audience? \
                #     Is the product and its key features (as inferred from the image) communicated in an understandable way? \
                #     Truthfulness and Absence of Deception (Message & Visuals): \
                #     Are there any textual claims or visual representations that could be considered exaggerated, ambiguous, or deceptive? \
                #     Does the image or text promise guaranteed returns, “certain success,” “zero risk,” or use unsubstantiated superlatives? \
                #     Are important facts or context visually or textually omitted in a way that could mislead or create an unrealistic expectation? \
                #     Risk Disclosure (Text & Placement): \
                #     Are the inherent risks of the product or service, if applicable, disclosed prominently and clearly? \
                #     If there are warnings or “fine print,” are they legible, conspicuous, and presented appropriately (in terms of size, contrast, and placement) relative to the main message? \
                #     Is the emphasis on risks proportional to the emphasis placed on potential benefits (both textually and visually)? \
                #     Information on Costs and Fees (Text & Clarity): \
                #     If the image mentions or alludes to costs/fees, does it do so in a transparent and clear manner, or does it downplay or hide them? \
                #     Inclusion of Required Disclaimers & Legends (Text & Legibility): \
                #     Does the image contain all the legal legends and disclaimers required by the regulator in the specified jurisdiction? (E.g., full entity name, regulatory body, specific warnings, etc.). \
                #     Are these legends easily legible and distinguishable? \
                #     Suitability for Target Audience (Visuals & Tone): \
                #     Are the tone, language (if any), and imagery appropriate for the inferred target audience? \
                #     Does the image avoid exploiting the inexperience, lack of knowledge, or emotional vulnerabilities of certain groups? \
                #     Analysis of Specific Visual Elements: \
                #     Do the images (e.g., photos of luxury lifestyles, unrealistic upward-trending charts, symbols of security) or colors create a false sense of guaranteed success, opulence, or safety that does not align with the true nature of the financial product? \
                #     Are there any images or icons that could be misinterpreted or cause confusion? \
                #     Expected Response Format \
                #     Please provide your evaluation in the following structured format: \
                #     Final Verdict: (Choose one of the three options) \
                #     ✅ Compliant: The asset meets regulatory standards. \
                #     ⚠️ Compliant with Remarks: The asset is generally compliant but requires minor adjustments to mitigate potential risks. \
                #     ❌ Non-Compliant: The asset clearly violates one or more regulations and should not be published. \
                #     Executive Summary: A brief paragraph summarizing the main findings of your analysis of the image. \
                #     Detailed Analysis by Criterion: A point-by-point breakdown of your evaluation, making explicit reference to the visual and/or textual elements detected in the image to justify your findings for each of the 7 criteria.", \
                image,
            ]

            response = self.model.generate_content(contents, stream=False)
            print(response.text)
            
            # Check response errors
            print('response.prompt_feedback: ', response.prompt_feedback)
            print('response.prompt_feedback.block_reason: ', response.prompt_feedback.block_reason)
            print('response.candidates: ', response.candidates)
            print('response.candidates[0].finish_reason: ', response.candidates[0].finish_reason)
            print('response.text: ', response.text)
            if response.prompt_feedback and response.prompt_feedback.block_reason:
                return {'status': 'Error', 'reason': 'La solicitud fue bloqueada por la API de Gemini: {r}'.format(r=response.prompt_feedback.block_reason)}
            # elif response.candidates and response.candidates[0].finish_reason != 'STOP':
            #     return {'status': 'Error', 'reason': 'La generación de contenido no finalizó correctamente: {r}'.format(r=response.candidates[0].finish_reason)}
            elif not response.text:
                return {'status': 'Error', 'reason': 'La API de Gemini no devolvió ninguna respuesta de texto.'}

            gemini_reply = response.text.strip()

            return_dict = {
                'image_metadata': image_metadata,
                'response': gemini_reply,
            }

            if 'Yes' in gemini_reply:
                return_dict['status'] = 'approved'
                return_dict['reason'] = gemini_reply
            elif 'Pending' in gemini_reply:
                return_dict['status'] = 'pending'
                return_dict['reason'] = gemini_reply
            else:
                return_dict['status'] = 'rejected'
                return_dict['reason'] = gemini_reply
            return return_dict

        except Exception as e:
            return {'status': 'Error', 'reason': 'Error al comunicarse con la API de Gemini: {e}'.format(e=e)}
