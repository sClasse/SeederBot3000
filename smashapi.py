import json
from graphqlclient import GraphQLClient
from config import smashgg_API, smashgg_API_version

def create_client():
# This function is just to initialize a graphQL client.
    client = GraphQLClient('https://api.smash.gg/gql/' + smashgg_API_version)
    client.inject_token('Bearer ' + smashgg_API)
    return client
    
def findSeeds(phaseId):
# This function is for grabbing the initial seeded list of teams and players for manipulation.
    data = create_client().execute('''
        query GetPhaseSeeds($phaseId: ID!) {
            phase(id: $phaseId) {
                numSeeds
                seeds(query: {page: 1, perPage: 2})
                    {
                    pageInfo {
                        total
                        totalPages
                    }
                    nodes {
                        id
                        seedNum
                        entrant {
                            name
                            participants {
                                gamerTag
                                connectedAccounts
                                }
                            }
                        }
                    }
                }
            }''',
        {
            "phaseId": phaseId
        }
    )
    seeds = json.loads(data)
    print(seeds)
    if 'errors' in seeds:
        return print(f"Error: {seeds['errors']}")
    else:
        return seeds

def plantSeeds(phaseId, seeds):
# This function will upload the new seeds directly to smash.gg
# The seeds list must be exactly "seeds[seedId: ID!, seedNum: ID!, phaseGroupId: ID]"
    status = create_client().execute('''
        mutation UpdatePhaseSeeding($phaseId: ID!, $seedMapping: [UpdatePhaseSeedInfo]!) {
            updatePhaseSeeding(phaseId: $phaseId, seedMapping: $seedMapping) {
                id
            }
        }''',
        {
            "phaseId": phaseId,
            "seedMapping": seeds
        }
    )
    errorCheck = json.loads(status)
    if 'errors' in errorCheck:
        return print(f"Error: {errorCheck['errors']}")
    else:
        return print("Success!")