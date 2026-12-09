#Importing necessary libraries-------------------------------------------->
import streamlit as st
from openai import OpenAI
import time

# Setting up the Streamlit page configuration
st.set_page_config(page_title = "Interview Simulator", page_icon=":speech_balloon:", layout="wide")

st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem;
        }
    </style>
""", unsafe_allow_html=True)

#Setting page title ----------------------------->
st.title("Prep-Mate AI", anchor="prepmate")


# Initialize session state
if "welcome_shown" not in st.session_state:
    st.session_state.welcome_shown = False

# Welcome screen
if not st.session_state.welcome_shown:

    # Display welcome GIF
    st.image("welcome.gif", use_container_width=True)

    st.markdown(
        "<h2 style='text-align: center;'>Welcome to AI Interview Simulator!</h2>",
        unsafe_allow_html=True
    )

    # Wait for 3 seconds
    time.sleep(3)

    # Mark welcome screen as completed
    st.session_state.welcome_shown = True

    # Rerun the application
    st.rerun()


# Setting up the Session state variables to track the progress of the interview---------------->

if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False

if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False

if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown = False

if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0

if "messages" not in st.session_state:
    st.session_state.messages = []



# Helper functions to update session state-------------------------------->
def complete_setup():
    st.session_state.setup_complete = True

def show_feedback():
    st.session_state.feedback_shown = True



# Setup stage for collecting user details-------------------------------->
if not st.session_state.setup_complete and not st.session_state.chat_complete and not st.session_state.feedback_shown:
    st.subheader("Personal Information", divider="rainbow")

    if "name" not in st.session_state:
        st.session_state['name'] = ""
    if "experience" not in st.session_state:
        st.session_state['experience'] = ""
    if "skills" not in st.session_state:
        st.session_state['skills'] = ""

    st.session_state['name'] = st.text_input(label = "Name:", max_chars = 40 , placeholder="Enter your name here")
    st.session_state['experience'] = st.text_area(label = "Experience:",value = st.session_state['experience'], max_chars = 1000, height= None, placeholder="Enter your experience here")
    st.session_state['skills'] = st.text_area(label = "Skills:", value= st.session_state['skills'], max_chars = 1000, height = None, placeholder= "Enter your skills here")


    # Test labels for personal information--------------------------------->
    st.subheader("Company and Position", divider = 'rainbow')

    if "position" not in st.session_state:
        st.session_state['position'] = "Data Scientist"
    if "level" not in st.session_state:
        st.session_state['level'] = "Junior"
    if "company" not in st.session_state:
        st.session_state['company'] = "Google"

    col1, col2 = st.columns(2)
    with col1:
        st.session_state['position'] = st.selectbox(label = "Current Position:", options = ["Data Scientist", "Data engineer", "ML Engineer", "SAP IBP Consultant", "Financial Analyst", "Software Engineer", "Product Manager", "UX Designer", "Other"])
    with col2:
        st.session_state['level'] = st.radio(label = "Choose Level:", options = ["Junior", "Mid-level", "Senior"], horizontal = True)

    st.session_state['company'] = st.selectbox(label = "Company:", options = ["Google", "Microsoft", "Amazon", "Meta", "Apple", "Infosys", "Nvidia", "Airbnb"])


    # Test labels for company and position information----------------------------->
    st.write(f"**Your information**: {st.session_state['level']} {st.session_state['position']} at {st.session_state['company']}")


    # A button to complete the setup stage and start the interview----------------------------->
    if st.button("Start Interview", on_click=complete_setup):
        st.write("Setup complete! Initializing the interview...")


# Interview stage--------------------------------------------->
if st.session_state.setup_complete and not st.session_state.chat_complete and not st.session_state.feedback_shown:
    
    # Display a welcome message and prompt the user to introduce themselves
    st.info(
    """
    Start by introducing yourself
    """,
    icon="👋",
    )

    # Initialize the OpenAI client using the API key from Streamlit's secrets----------------------------->
    client = OpenAI(api_key = st.secrets['OPENAI_API_KEY'])

    if "openai_model" not in st.session_state:
        st.session_state['openai_model'] = "gpt-4o-mini"

    # Adding a system message to the "messages" list-------------------------------->
    if not st.session_state.messages:
        st.session_state.messages = [{"role": "system", "content": f'''You are an HR executive that interviews an interviewee called {st.session_state['name']} with experience 
        {st.session_state['experience']} and skills {st.session_state['skills']}. You should interview him for the position {st.session_state['level']} {st.session_state['position']} 
        at the company {st.session_state['company']}. Start by asking questions based on the provided user's information in a friendly conversation.'''}] 

    # Displaying the chat messages from the "messages" list, excluding system messages--------->
    for message in st.session_state.messages:
            if message['role'] != "system":
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

    # Handling user input and generating assistant responses----------------------------->
    if st.session_state.user_message_count < 5:
        if prompt := st.chat_input("Your text here..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            # Assistant's response------------------------------->
            if st.session_state.user_message_count < 4:
                with st.chat_message("assistant"):
                    response = client.responses.create(
                        model=st.session_state["openai_model"],
                        input=[
                            {"role": m['role'], "content": m['content']} for m in st.session_state.messages
                        ],
                        stream=True
                    )
                    stream = st.write_stream(response)
                    st.session_state.messages.append({"role": "assistant", "content": stream})
            st.session_state.user_message_count += 1


    if st.session_state.user_message_count >= 5:
        st.session_state.chat_complete = True

# Initializing Feedback stage--------------------------------------------->
if st.session_state.chat_complete and not st.session_state.feedback_shown:
    if st.button("Get Feedback", on_click=show_feedback):
        st.write("Fetching Feedback ...")

if st.session_state.feedback_shown:
    st.subheader("Feedback", divider="rainbow")

    conversation_history = "\n".join([f"{msg['role']}: {msg['content']}" for msg in st.session_state.messages])

    # Initialize new OpenAI client instance for feedback----------------------------->
    feedback_client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    # Generate feedback using the stored messages and write a system prompt for the feedback----------------------------->
    feedback_completion = feedback_client.responses.create(
        model=st.session_state["openai_model"],
        input=[
            {"role": "system", "content": """You are a helpful tool that provides feedback on an interviewee performance.
             Before the Feedback give a score of 1 to 10.
             Follow this format:
             Overal Score: //Your score
             Feedback: //Here you put your feedback
             Give only the feedback do not ask any additional questins.
              """},
            {"role": "user", "content": f"This is the interview you need to evaluate. Keep in mind that you are only a tool. And you shouldn't engage in any converstation: {conversation_history}"}
        ]
    )

    st.write(feedback_completion.output_text)

    # Button to restart the interview----------------------------->
    if st.button("Restart Interview", type="primary"):
            st.session_state.clear()
            st.rerun()