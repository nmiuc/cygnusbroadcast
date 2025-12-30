import requests
import json
import logging

logger = logging.getLogger('CygnusLogger')

def main(numero, mensaje, url_video, token_dinamico):
    url_api = 'https://www.wasenderapi.com/api/send-message'
    headers = {'Authorization': f'Bearer {token_dinamico}', 'Content-Type': 'application/json'}
    
    # Estandarización de número
    num_limpio = ''.join(filter(str.isdigit, str(numero)))
    if len(num_limpio) == 10: final_num = '+1' + num_limpio
    elif len(num_limpio) == 11 and num_limpio.startswith('1'): final_num = '+' + num_limpio
    else: final_num = num_limpio

    payload = {'to': final_num, 'videoUrl': url_video.strip() if url_video else '', 'text': mensaje}
    try:
        r = requests.post(url_api, headers=headers, json=payload, timeout=30)
        return (True, r.text) if r.status_code == 200 else (False, f'Error {r.status_code}: {r.text}')
    except Exception as e:
        return False, str(e)
