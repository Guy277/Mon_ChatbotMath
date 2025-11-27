🚀 Prochaines Étapes pour Lancer
Installation : pip install -r requirements.txt

Configuration : Renseignez votre clé dans le fichier .env.

Lancement : python app.py

Ouverture : http://127.0.0.1:5000/

Votre assistant pédagogique est maintenant prêt !



<script type="text/javascript" id="MathJax-script" async
        src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js">
    </script>
    <script>
        // Configuration de MathJax
        window.MathJax = {
            tex: {
                // Définir uniquement les doubles dollars comme délimiteurs
                displayMath: [['$$', '$$']] 
            },
            options: {
                // L'option processEveryTime permet de scanner l'élément à chaque appel
                processEveryTime: true, 
                // Cibler le conteneur principal pour garantir que tout est inclus
                processClass: 'message', 
                ignoreHtmlClass: 'ignore-math' 
            }
        };
    </script>
    ```

### 2. Mise à jour de la fonction `addMessage` (Assurance du Rendu)

La fonction JavaScript est là pour demander le rendu. Assurez-vous que l'appel à `MathJax.typesetPromise` est bien présent et ciblant l'élément nouvellement créé.

Vérifiez que cette version est bien utilisée dans votre `<script>` principal **en bas** de `index.html` :

```javascript
// Fonction pour traiter et afficher le message
function addMessage(text, sender) {
    const messageElement = document.createElement('div');
    // ... (autres classes)
    messageElement.classList.add('message', sender === 'user' ? 'user-message' : 'bot-message');
    
    let formattedText = text.replace(/\n/g, '<br>');

    // Injecter le texte dans l'élément
    messageElement.innerHTML = formattedText;
    messagesDiv.appendChild(messageElement);
    
    // ⚠️ Appel MathJax ⚠️
    if (sender === 'bot' && window.MathJax) {
        // Demander à MathJax de traiter uniquement ce nouvel élément
        MathJax.typesetPromise([messageElement]).catch((err) => console.error('MathJax Error during typeset:', err));
    }
    
    messagesDiv.scrollTop = messagesDiv.scrollHeight; // Fait défiler
}