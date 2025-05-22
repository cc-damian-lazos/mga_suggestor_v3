
async function processMessage() {
    try {
        const user_input = document.getElementById('user-input');
        const user_message = user_input.value;

        if (!user_message.trim()) throw new Error('No se mandó ningun texto');

        create_box_message('usuario', user_message);

        const ai_query = await ask_to_ai(user_message);
        let ai_response = await ai_query.json();

        create_box_message('ai', ai_response.response);

        user_input.value = '';

    } catch (e) {
        console.log(e)
        return new Error(`Hubo un error: ${e}`)
    }
}

async function create_box_message(sender, message) {
    try {
            let messages_box = document.getElementById('chat-box');
            let new_box_message = document.createElement('div');
            new_box_message.className = 'message ' + sender.toLowerCase();
            new_box_message.innerHTML = `<strong>${sender}:</strong> ${message}`;
            messages_box.appendChild(new_box_message);
            messages_box.scrollTop = messages_box.scrollHeight;
        } catch (e) {
        console.log(`Occurrió el siguiente error: ${e}`)
        return new Error(`Hubo un error: ${e}`)
    }
};

async function ask_to_ai(user_message) {
    try {
        const ai_answer = await fetch(
            '/chat',
            {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({user_message})
            }
        );

        return ai_answer

    } catch (e) {
        console.log(`Ocurrió este error: ${e}`)
        return new Error(`Hubo un error: ${e}`)
    }
}

document.getElementById('user-input').addEventListener('keydown', function(event) {
    if (event.key == 'Enter') {
        event.preventDefault();
        processMessage()
    }
});